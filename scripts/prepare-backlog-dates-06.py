"""Record five completed, scoped cover/closing-page primary-date reviews."""
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from viewer.server import validate_review

BASE = ROOT/'data/pilot/2026-11-01'
OUT = ROOT/'data/pilot/2026-12-21-backlog-dates-06'
BACKLOG = ROOT/'data/pilot/2026-12-21-backlog-dates-05-completion/date-review-backlog.json'
SPECS = [('EFTA00006055',
  None,
  None,
  11,
  'Signature: Date.',
  [1, 2, 10, 11],
  [(1, 'Mission Statement'), (10, 'BVC 100 (7/15)'), (11, 'Signature: Date.')],
  'The inspected brochure pages and application pages 10–11 do not establish one issue or assembly day for this '
  'mixed packet. A source-visible handwritten 10/15/19 in the application signature/date field is a component '
  'entry, not a date for the brochure or whole PDF; the native text omits it and remains unchanged. Printed '
  'form/revision markers, deadlines and time limits are separate. Only pages 1, 2, 10 and 11 were visually '
  'reviewed; remaining pages were not. Primary date uncertain; no signature, identity, eligibility, application '
  'submission or service outcome verified.'),
 ('EFTA00009550',
  '2007-05-08',
  'transcript_session',
  2,
  'on the 8th day of may, 2007.',
  [1, 2, 34, 35, 36],
  [(1, 'Nay 8, 2007'),
   (2, 'on the 8th day of may, 2007.'),
   (35, 'on the 8th day of May, 2007.'),
   (35, 'Dated at West Palm Beach, Florida this 23rd day')],
  'The source cover and introductory testimony page establish the May 8, 2007 session; the reporter certificate '
  'on page 35 repeats that session day. The certificate is separately dated May 23, 2007, not the testimony date. '
  'Native cover text reads Nay rather than May and is preserved. Only pages 1, 2 and 34–36 were visually '
  'inspected; page 36 is sparse. No complete testimony review, identity resolution, signature authentication or '
  'verification of assertions.'),
 ('EFTA00009676',
  None,
  None,
  1,
  'APRIL 2008',
  [1, 2, 36, 37],
  [(1, 'APRIL 2008'), (36, 'ATTACHMENT B'), (37, '10a. Date')],
  'The cover gives April 2008 at month precision only. No day is inferred, including April 1. The inspected '
  'attachment form has a separate older version marker and unfilled date fields; these do not establish a guide '
  'issue day. Only pages 1, 2, 36 and 37 visually inspected, not the full guide. Primary day remains uncertain; '
  'no current policy, access permission or release authorization assessed, and source instructions were not '
  'executed.'),
 ('EFTA00039295',
  '2008-01-24',
  'report',
  1,
  'DATE: 1/24/2008',
  [1, 2, 17],
  [(1, 'DATE: 1/24/2008'), (1, 'CORRECTED COPY 2/11/2008'), (2, '1/24/2008'), (17, '1/24/2008')],
  'The primary date uses the Program Statement DATE field January 24, 2008, also printed in the inspected page 2 '
  'and 17 headers. The separate CORRECTED COPY 2/11/2008 marker identifies a correction/version day and is not '
  'substituted for that statement date. P5264.08 is an identifier, not a date. Only pages 1, 2 and 17 visually '
  'inspected; no full policy review, current-law assessment, implementation or compliance claim.'),
 ('EFTA02731023',
  '2023-07-24',
  'letter',
  1,
  'July 24, 2023',
  [1, 13, 16],
  [(1, 'July 24, 2023'), (13, 'questions no later than September I, 2023:'), (16, 'Sincerely,')],
  'The letter date is explicitly July 24, 2023 on page 1. The September 1, 2023 response deadline on page 13 and '
  'earlier referenced events/correspondence are separate roles. Native deadline text uses I rather than 1 and '
  'remains unchanged. Closing page 16 completes the letter context without establishing delivery or a response. '
  'Only pages 1, 13 and 16 visually inspected; financial/tax assertions, amounts, signatures, identities and '
  'outcomes were not independently verified; questions and source instructions were not acted upon.')]


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path,value):
    path.write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')


def main():
    if OUT.exists():
        raise ValueError('Frozen pass already exists; do not overwrite.')
    baseline=ROOT/'tmp/pre-backlog-dates06-pilot.json'
    if baseline.exists():
        raise ValueError('Baseline already exists; inspect before continuing.')
    base=read(BASE/'date-reviews.json');old=base['reviews'][:];before_sha=sha(BASE/'date-reviews.json')
    prior=read(BACKLOG)['documents'];ids={s[0] for s in SPECS}
    if not ids <= {r['file_id'] for r in prior} or ids & {r['file_id'] for r in old}:
        raise ValueError('Selection is no longer an unreviewed backlog subset.')
    metrics={r['file_id']:r for r in read(BASE/'metrics.json')['files']}
    downloads={r['file_id']:r for r in read(BASE/'downloads.json')['files']}
    reviews=[];sources=[]
    for fid,day,kind,page,quote,inspected,anchors,notes in SPECS:
        metric=metrics[fid];pdf=BASE/downloads[fid]['local_path'];xp=BASE/metric['extraction_path'];ex=read(xp)
        if sha(pdf)!=metric['sha256'] or ex['source_sha256']!=metric['sha256']:
            raise ValueError('Original source changed.')
        row=dict(file_id=fid,dataset=metric['dataset'],source_sha256=metric['sha256'],
            status='dated' if day else 'uncertain',primary_date=day,date_type=kind,
            precision='day' if day else None,evidence_page=page,evidence_quote=quote,notes=notes,
            review_method='Codex source-render/native-text comparison at PDFium scale 1.8. '
                'Nineteen selected full source pages across five PDFs; all other pages outside visual scope. '
                'Not full 117-page visual/content review, independent authentication or transcript repair.',
            timezone_policy='Use displayed source calendar day; no timezone inference or conversion.',
            reviewed_on='2026-12-21',inspected_pdf_pages=inspected,
            supporting_evidence=[dict(pdf_page=n,quote=q,native_text_sha256=hashlib.sha256(ex['pages'][n-1]['text'].encode()).hexdigest()) for n,q in anchors])
        validate_review(row,metric,ex);reviews.append(row)
        sources.append(dict(file_id=fid,dataset=metric['dataset'],pdf_pages=metric['page_count'],
            source_pdf_path=pdf.relative_to(ROOT).as_posix(),source_sha256=metric['sha256'],
            native_extraction_path=xp.relative_to(ROOT).as_posix(),native_extraction_sha256=sha(xp),
            page_text_sha256={str(p['page']):hashlib.sha256(p['text'].encode()).hexdigest() for p in ex['pages']},
            visually_inspected_pdf_pages=inspected,
            regional_pages=[dict(pdf_page=inspected[-1],regions=['top 25%','bottom 25%'])] if kind=='presentation' else []))
    # Validate all selected records before touching the consolidated metadata.
    OUT.mkdir();(OUT/'extractions').mkdir()
    shutil.copyfile(ROOT/'site-dist/data/pilot.json',baseline)
    base['reviews']=old+reviews
    base['scope']='Consolidated original-pilot primary-date reviews; prior entries preserved. Five additional scoped cover/closing-page reviews on 2026-12-21; dated entries alone participate in primary-date filters.'
    write(BASE/'date-reviews.json',base)
    assert read(BASE/'date-reviews.json')['reviews'][:len(old)]==old
    shutil.copyfile(BASE/'date-reviews.json',OUT/'extractions/base-date-reviews.json')
    write(OUT/'date-reviews.json',dict(schema_version=1,reviewed_on='2026-12-21',
        scope='Five existing PDFs / 117 pages hash-bound. Nineteen selected source pages visually inspected, not complete-document review. Three dated and two uncertain; no new acquisition.',reviews=reviews))
    write(OUT/'review-sources.json',dict(schema_version=1,source_batch=BASE.relative_to(ROOT).as_posix(),
        reviewed_on='2026-12-21',backlog_checkpoint=BACKLOG.relative_to(ROOT).as_posix(),
        backlog_checkpoint_sha256=sha(BACKLOG),published_baseline_sha256=sha(baseline),
        prior_consolidated_date_reviews_sha256=before_sha,prior_review_count=len(old),
        consolidated_base_date_reviews_sha256=sha(BASE/'date-reviews.json'),source_files=sources,
        scope='New bounded metadata backup and private consolidated-date snapshot only. Original PDF/native files remain at their existing paths and in prior verified private R2 archives. Not a duplicate registered viewer batch. All 117 native page hashes are provenance bindings, not visual-review coverage.'))
    print('Recorded five scoped reviews: three supported dates, two uncertain; prior 62 reviews preserved.')


if __name__=='__main__':
    main()
