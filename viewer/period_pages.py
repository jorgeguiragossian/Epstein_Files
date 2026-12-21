"""Source-bound statement page ranges; unknown boundaries retain explicit fallback."""
import hashlib
from datetime import date

ROLES = {'statement_reporting_period', 'transaction_reporting_period'}


def reviewed_periods(doc):
    result = []
    maximum = doc.get('page_count') or max((p['number'] for p in doc.get('pages', [])), default=0)
    for observation in doc.get('source_quality_review', {}).get('date_observations', []):
        if observation['role'] not in ROLES:
            continue
        start, end = observation.get('period_start'), observation.get('period_end')
        if not start or not end:
            continue
        if date.fromisoformat(start).isoformat() != start or date.fromisoformat(end).isoformat() != end or start > end:
            raise ValueError('Invalid reviewed reporting period.')
        period = dict(start=start, end=end, pdf_page=observation.get('pdf_page'))
        if 'page_scope' in observation:
            scope = observation['page_scope']
            if not isinstance(scope, dict) or set(scope) != {'pdf_page_start', 'pdf_page_end'}:
                raise ValueError('Invalid reporting-period page scope.')
            first, last = scope['pdf_page_start'], scope['pdf_page_end']
            if (type(first) is not int or type(last) is not int or first < 1 or last < first
                    or (maximum and last > maximum)
                    or (period['pdf_page'] is not None and not first <= period['pdf_page'] <= last)):
                raise ValueError('Invalid reporting-period page scope.')
            period['page_scope'] = dict(scope)
        result.append(period)
    return result


def select_period_pages(periods, page_numbers, start='', end=''):
    """Union matching components once; one unknown matching scope means legacy full PDF."""
    available = set(page_numbers)
    matched = [p for p in periods if (not start or p['end'] >= start) and (not end or p['start'] <= end)]
    if not matched:
        return set(), None
    allowed = set()
    fallback = False
    for period in matched:
        scope = period.get('page_scope')
        if scope is None:
            fallback = True
        else:
            pages = set(range(scope['pdf_page_start'], scope['pdf_page_end'] + 1))
            if not pages <= available:
                raise ValueError('Reporting-period scope references unavailable PDF pages.')
            allowed.update(pages)
    if fallback:
        allowed = available
    return allowed, dict(mode='whole_document_fallback' if fallback else 'reviewed_pages',
                         period_page_count=len(allowed))


def scope_counts(scopes):
    return dict(reviewed_page_documents=sum(s['mode'] == 'reviewed_pages' for s in scopes),
                whole_document_fallback_documents=sum(s['mode'] == 'whole_document_fallback' for s in scopes))


def attach_page_scopes(prepared, manifest):
    """Validate all evidence before attaching a separate overlay; never edit native text."""
    if manifest.get('schema_version') != 1:
        raise ValueError('Unsupported reporting-period page review.')
    by_id = {m['file_id']: (m, ex) for m, _, ex, _ in prepared}
    seen = set()
    updates = []
    reviews = [(r, True) for r in manifest['reviews']]
    reviews += [(r, False) for r in manifest.get('deferred_reviews', [])]
    if not reviews:
        raise ValueError('Reporting-period review is empty.')
    for review, accepted in reviews:
        fid = review['file_id']
        if fid in seen or fid not in by_id:
            raise ValueError('Duplicate or unknown reporting-period source.')
        seen.add(fid)
        metric, extracted = by_id[fid]
        if review['source_sha256'] != metric['sha256'] or review['pdf_pages'] != metric['page_count']:
            raise ValueError('Reporting-period PDF source changed.')
        pages = {p['page']: p['text'] for p in extracted['pages']}
        evidence = {p['pdf_page']: p for p in review['page_evidence']}
        if len(evidence) != len(review['page_evidence']) or set(evidence) != set(pages):
            raise ValueError('Incomplete reporting-period boundary evidence.')
        for number, ev in evidence.items():
            if hashlib.sha256(pages[number].encode()).hexdigest() != ev['native_text_sha256']:
                raise ValueError('Reporting-period native page changed.')
        quality = metric.get('source_quality_review', {})
        observations = quality.get('date_observations', [])
        period_observations = [o for o in observations if o['role'] in ROLES and o.get('period_start') and o.get('period_end')]
        if not accepted:
            periods = [{k: o[k] for k in ('role','period_start','period_end','pdf_page')} for o in period_observations]
            if (review.get('status') != 'unresolved' or not periods or review.get('periods') != periods
                    or any('page_scope' in o for o in period_observations)
                    or 'components' in review or 'page_scope' in review
                    or not review.get('scope') or 'reporting_period_boundary_review' in quality):
                raise ValueError('Unresolved boundary review changed or promotes a page range.')
            updates.append((quality, review, None))
            continue
        if len(review['components']) != len(period_observations):
            raise ValueError('Reviewed reporting-period coverage changed.')
        covered = set()
        pending = []
        for component in review['components']:
            first, last = component['pdf_page_start'], component['pdf_page_end']
            if type(first) is not int or type(last) is not int or first < 1 or last < first or last > metric['page_count']:
                raise ValueError('Invalid component page bounds.')
            selected = set(range(first, last + 1))
            if covered & selected:
                raise ValueError('Overlapping statement components.')
            covered.update(selected)
            matches = [o for o in period_observations if
                       (o['role'], o['period_start'], o['period_end'], o['pdf_page']) ==
                       (component['role'], component['period_start'], component['period_end'], first)]
            if len(matches) != 1 or 'page_scope' in matches[0]:
                raise ValueError('Component does not match an unchanged reviewed period.')
            for number in selected:
                ev = evidence[number]
                if (ev['printed_page'], ev['printed_total']) != (number-first+1, last-first+1):
                    raise ValueError('Printed statement pagination does not support range.')
            pending.append((matches[0], dict(pdf_page_start=first, pdf_page_end=last)))
        if covered != set(pages):
            raise ValueError('Statement page partition is incomplete.')
        updates.append((quality, review, pending))
    for quality, review, pending in updates:
        if pending is None:
            quality['reporting_period_boundary_review'] = dict(status='unresolved',
                method=manifest['method'], reviewed_on=manifest['reviewed_on'],
                source_sha256=review['source_sha256'],
                inspected_pdf_pages=sorted(p['pdf_page'] for p in review['page_evidence']),
                scope=review['scope'])
            continue
        for observation, scope in pending:
            observation['page_scope'] = scope
        quality['reporting_period_page_review'] = dict(method=manifest['method'],
            reviewed_on=manifest['reviewed_on'], source_sha256=review['source_sha256'],
            inspected_pdf_pages=sorted(p['pdf_page'] for p in review['page_evidence']),
            component_count=len(review['components']), scope=review['scope'])
