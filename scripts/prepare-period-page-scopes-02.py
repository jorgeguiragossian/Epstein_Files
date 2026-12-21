"""Record the completed 44-page boundary review without changing earlier evidence."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT/'data/pilot/2026-12-21-reporting-period-pages-02'
SELECTION = {
    '2026-11-08-wave-03': {'EFTA01280951': 2, 'EFTA01283668': 14, 'EFTA01285058': 3,
                         'EFTA01286095': 2, 'EFTA01287122': 4, 'EFTA01288151': 3},
    '2026-12-20-wave-13': {'EFTA01285837': 4, 'EFTA01288148': 3},
    '2026-12-20-wave-19': {'EFTA01285834': 3, 'EFTA01288145': 3},
    '2026-12-20-wave-23': {'EFTA01288154': 3},
}
DEFERRED = 'EFTA01283668'
SECTIONS = ['Contacts / as of June 30', 'Intentionally blank',
            'Portfolio summary / as of June 30', 'Regional diversification / as of June 30',
            'Currency diversification / as of June 30', 'Detailed portfolio / as of June 30',
            'Transaction summary / June 1–30', 'Foreign-currency transaction summary / June 1–30',
            'Transaction details / June 1–30', 'Transaction details / June 1–30',
            'Disclaimer / as of June 30', 'Disclaimer / as of June 30',
            'Disclaimer / as of June 30', 'Intentionally blank']


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    target = FOLDER/'review.json'
    if target.exists():
        raise ValueError('Frozen boundary review already exists; do not overwrite.')
    registry_path = ROOT/'data/pilot/viewer-batches.json'
    registry = read(registry_path)
    if registry.get('additional_reporting_period_page_scopes'):
        raise ValueError('Additional reviews already registered; inspect before extending.')
    reviews, deferred, parents = [], [], []
    for batch, ids in SELECTION.items():
        folder = ROOT/'data/pilot'/batch
        metrics = {r['file_id']: r for r in read(folder/'metrics.json')['files']}
        downloads = {r['file_id']: r for r in read(folder/'downloads.json')['files']}
        parent = folder/'table-date-role-reviews.json'
        parents.append(dict(path=parent.relative_to(ROOT).as_posix(), sha256=sha(parent)))
        prior = {r['file_id']: r for r in read(parent)['reviews']}
        for fid, count in ids.items():
            metric = metrics[fid]
            assert metric['page_count'] == count
            assert sha(folder/downloads[fid]['local_path']) == metric['sha256']
            extracted = read(folder/metric['extraction_path'])
            assert [p['page'] for p in extracted['pages']] == list(range(1,count+1))
            observations = [o for o in prior[fid]['date_observations']
                if o['role'] in ('statement_reporting_period','transaction_reporting_period')
                and o.get('period_start') and o.get('period_end')]
            assert len(observations) == 1
            period = {k: observations[0][k] for k in ('role','period_start','period_end','pdf_page')}
            row = dict(file_id=fid, source_sha256=metric['sha256'], pdf_pages=count,
                source_folder=folder.relative_to(ROOT).as_posix(),
                page_evidence=[dict(pdf_page=p['page'],
                    native_text_sha256=hashlib.sha256(p['text'].encode()).hexdigest(),
                    printed_page=p['page'], printed_total=None if fid == DEFERRED else count,
                    source_visible_pagination=str(p['page']) if fid == DEFERRED else f"{p['page']} of {count}",
                    section=SECTIONS[p['page']-1] if fid == DEFERRED else
                        ('Statement cover and activity' if p['page']==1 else 'Statement continuation or disclosure'))
                    for p in extracted['pages']])
            if fid == DEFERRED:
                row.update(status='unresolved', periods=[period],
                    scope='All 14 rendered pages inspected for section membership and pagination. '
                    'Printed page numbers run 1–14, without an explicit printed total. '
                    'Pages 1–6 are contacts/blank/portfolio and as-of sections, 7–10 explicitly cover June 1–30 transaction activity, '
                    '11–13 are as-of disclosures and 14 is intentionally blank. '
                    'No component range assigned: this pass does not settle whether to include only activity pages or the associated '
                    'portfolio/disclosure context. Whole-PDF fallback remains explicit. Existing June activity interval and separate '
                    'as-of observations remain unchanged; no new primary date or transaction interpretation.')
                deferred.append(row)
            else:
                assert period['pdf_page'] == 1
                component = {k: period[k] for k in ('role','period_start','period_end')}
                component.update(pdf_page_start=1, pdf_page_end=count)
                row.update(components=[component],
                    scope=f'Single reviewed statement component: PDF pages 1–{count}. '
                    'All source-visible page numbers/totals checked; includes statement continuations and disclosures. '
                    'Same page selection as the previous whole-PDF fallback, now supported by a boundary review. '
                    'No financial values, account ownership, identities or transactions independently verified.')
                if fid == 'EFTA01280951':
                    row['scope'] += ' The separate prior-month service-charge analysis on page 1 is not promoted to another statement component.'
                reviews.append(row)
    value = dict(schema_version=1, reviewed_on='2026-12-21',
        method='Codex editorial source-layout review of all 44 full rendered pages across eleven PDFs, '
               'PDFium scale 1.8. Statement headers, printed pagination, continuation/disclosure sections and PDF boundaries compared. '
               'Component membership only; not cell-by-cell financial verification, identity resolution or independent authentication. '
               'Source instructions not acted upon; native text and prior OCR limitations unchanged.',
        date_role_sources=parents, reviews=reviews, deferred_reviews=deferred)
    FOLDER.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    registry['additional_reporting_period_page_scopes'] = [dict(
        path=target.relative_to(ROOT).as_posix(), sha256=sha(target))]
    registry_path.write_text(json.dumps(registry,indent=2)+'\n',encoding='utf-8')
    print('Recorded ten statement ranges / 30 pages; one unresolved report / 14 pages. Earlier evidence preserved.')


if __name__ == '__main__':
    main()
