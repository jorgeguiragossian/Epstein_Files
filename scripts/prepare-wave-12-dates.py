"""Adjudicate wave 12 dates from cited source pages without replacing native text."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from viewer.server import validate_review

FOLDER = ROOT/'data/pilot/2026-11-15-wave-12'
DECISIONS = {
    'EFTA00009747': ('2019-11-19', 'court_filing', 'Filed 11/19/19',
        'Printed court docket header on source page 1 establishes the filing day. Day 19 makes month/day order unambiguous. This dates filing of the indictment, not alleged August events, annotation creation or any finding of guilt. Page-20 handwriting and errorful local OCR are not used to establish this date.'),
    'EFTA00019484': ('2021-03-24', 'email_sent', 'Date: Wed, 24 Mar 2021 15:19:56 +0000',
        'Outer email Date row visually confirmed. Earlier quoted transmissions, proposed grand jury schedule and attachment content are separate roles. Redacted participants remain unavailable; this does not verify unique messages or separately acquire referenced attachments.'),
    'EFTA00027884': ('2019-12-11', 'transcript_session', 'December 11, 2019',
        'Cover identifies Conference on December 11, 2019 at 11:30 a.m. Primary date is the displayed session day, not transcript production, filing or dates mentioned by speakers. Source prose remains attributed; content review is bounded.'),
    'EFTA00033965': (None, None, 'Psych Observation 7/8/19 6 pm until 7/10/19 at 9 am (I/M companion utilized)',
        'Sparse note records a start/end observation interval; it does not establish the note issue, creation or assembly day. Do not select an interval endpoint as a primary document date or infer an identity or diagnosis. Numeric ordering is not independently adjudicated here.'),
    'EFTA00039022': (None, None, 'Start Date: 2023-10-10 19:30:00 +0000',
        'Calendar export distinguishes scheduled start/end, created, modified and DTSTAMP fields. No single issue/export day is established. Scheduled start is not a sent-email date, proof of attendance or organizer/attendee identity; modification metadata does not date the underlying meeting. Retain uncertain primary date while preserving all visible metadata.'),
}

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def write(path, value):
    path.write_text(json.dumps(value, indent=2)+'\n', encoding='utf-8')

def main():
    metrics = read(FOLDER/'metrics.json')['files']
    downloads = {r['file_id']: r for r in read(FOLDER/'downloads.json')['files']}
    quality = {r['file_id']: r for r in read(FOLDER/'quality-review.json')['files']}
    reviews = []
    for metric in metrics:
        key = metric['file_id']
        extracted = read(FOLDER/metric['extraction_path'])
        day, role, quote, notes = DECISIONS[key]
        assert hashlib.sha256((FOLDER/downloads[key]['local_path']).read_bytes()).hexdigest() == metric['sha256'] == extracted['source_sha256']
        page_sha = hashlib.sha256(extracted['pages'][0]['text'].encode('utf-8')).hexdigest()
        assert quality[key]['inspected_page_text_sha256']['1'] == page_sha
        support = [dict(pdf_page=1, quote=quote, native_text_sha256=page_sha)]
        if key == 'EFTA00039022':
            for extra in ('Date Created: 2023-10-10 19:28:15 +0000', 'Date Modified: 2024-07-17 19:43:18 +0000', 'DTSTAMP: 2023-10-10 19:28:08 +0000'):
                support.append(dict(pdf_page=1, quote=extra, native_text_sha256=page_sha))
        row = dict(file_id=key, dataset=8, source_sha256=metric['sha256'],
            status='dated' if day else 'uncertain', primary_date=day, date_type=role,
            precision='day' if day else None, evidence_page=1, evidence_quote=quote,
            notes=notes, review_method='Codex visual comparison of cited source PDF page and native UTF-8 evidence, with existing bounded quality/OCR findings; editorial date adjudication, not independent authentication.',
            timezone_policy='Use the calendar day displayed in the source; no timezone inference or conversion.',
            inspected_pdf_pages=[1], supporting_evidence=support)
        validate_review(row, metric, extracted)
        reviews.append(row)
    target = FOLDER/'date-reviews.json'
    write(target, dict(schema_version=1, reviewed_on='2026-12-20',
        scope='Three primary dates (court filing, outer email and transcript session); two uncertain (observation interval and calendar metadata). Five cited source pages, no new briefs or native replacement.', reviews=reviews))
    status_path = FOLDER/'processing-status.json'
    status = read(status_path)
    status['document_date_status'] = 'three_dated_two_uncertain'
    status['remaining_review_items'] = [s for s in status['remaining_review_items'] if s != 'Primary dates unreviewed']
    status['remaining_review_items'].append('Observation note and calendar export primary dates remain uncertain')
    write(status_path, status)
    path = ROOT/'data/pilot/viewer-batches.json'
    registry = read(path)
    batch = next(b for b in registry['batches'] if b['path'] == FOLDER.relative_to(ROOT).as_posix())
    for name in ('date-reviews.json', 'processing-status.json'):
        batch['evidence_sha256'][name] = hashlib.sha256((FOLDER/name).read_bytes()).hexdigest()
    write(path, registry)
    print('Validated three dated and two uncertain reviews with source/page hashes; native extraction preserved.')

if __name__ == '__main__':
    main()
