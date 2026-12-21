"""Record seven completed single-page photograph primary-date reviews."""
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from viewer.server import validate_review

BASE = ROOT/'data/pilot/2026-11-01'
OUT = ROOT/'data/pilot/2026-12-21-backlog-dates-10'
BACKLOG = ROOT/'data/pilot/2026-12-21-backlog-dates-09-completion/date-review-backlog.json'
SPECS = [('EFTA00003159',
  None,
  None,
  1,
  'EFTA00003159',
  [1],
  [(1, 'EFTA00003159')],
  'Single-page photograph showing a person near an outdoor seating area; the full rendered source page was '
  'inspected at PDFium scale 1.8 for explicit date evidence. No supported capture, creation or source-record '
  'day was established. The EFTA footer is an identifier, not a date. Clothing, apparent events, visible '
  'locations/signs and file order do not establish a calendar day. No day was imported from another '
  'photograph, title sheet, log or external event timeline. Native sparse/garbled text remains unchanged. '
  'Embedded-camera metadata and external source-family linkage were not examined; no person was identified '
  'from appearance, and location, event, relationship or ownership claims were not authenticated. Primary '
  'date uncertain.'),
 ('EFTA00003167',
  None,
  None,
  1,
  'EFTA00003167',
  [1],
  [(1, 'EFTA00003167')],
  'Single-page photograph showing a person at a piano; the full rendered source page was inspected at PDFium '
  'scale 1.8 for explicit date evidence. No supported capture, creation or source-record day was '
  'established. The EFTA footer is an identifier, not a date. Clothing, apparent events, visible '
  'locations/signs and file order do not establish a calendar day. No day was imported from another '
  'photograph, title sheet, log or external event timeline. Native sparse/garbled text remains unchanged. '
  'Embedded-camera metadata and external source-family linkage were not examined; no person was identified '
  'from appearance, and location, event, relationship or ownership claims were not authenticated. Primary '
  'date uncertain.'),
 ('EFTA00003175',
  None,
  None,
  1,
  'EFTA00003175',
  [1],
  [(1, 'EFTA00003175')],
  'Single-page photograph showing a person indoors near a piano; the full rendered source page was inspected '
  'at PDFium scale 1.8 for explicit date evidence. No supported capture, creation or source-record day was '
  'established. The EFTA footer is an identifier, not a date. Clothing, apparent events, visible '
  'locations/signs and file order do not establish a calendar day. No day was imported from another '
  'photograph, title sheet, log or external event timeline. Native sparse/garbled text remains unchanged. '
  'Embedded-camera metadata and external source-family linkage were not examined; no person was identified '
  'from appearance, and location, event, relationship or ownership claims were not authenticated. Primary '
  'date uncertain.'),
 ('EFTA00003183',
  None,
  None,
  1,
  'EFTA00003183',
  [1],
  [(1, 'EFTA00003183')],
  'Single-page photograph showing a person seated on stairs; the full rendered source page was inspected at '
  'PDFium scale 1.8 for explicit date evidence. No supported capture, creation or source-record day was '
  'established. The EFTA footer is an identifier, not a date. Clothing, apparent events, visible '
  'locations/signs and file order do not establish a calendar day. No day was imported from another '
  'photograph, title sheet, log or external event timeline. Native sparse/garbled text remains unchanged. '
  'Embedded-camera metadata and external source-family linkage were not examined; no person was identified '
  'from appearance, and location, event, relationship or ownership claims were not authenticated. Primary '
  'date uncertain.'),
 ('EFTA00003191',
  None,
  None,
  1,
  'EFTA00003191',
  [1],
  [(1, 'EFTA00003191')],
  'Single-page photograph showing a group beside a red carpet; the full rendered source page was inspected '
  'at PDFium scale 1.8 for explicit date evidence. No supported capture, creation or source-record day was '
  'established. The EFTA footer is an identifier, not a date. Clothing, apparent events, visible '
  'locations/signs and file order do not establish a calendar day. No day was imported from another '
  'photograph, title sheet, log or external event timeline. Native sparse/garbled text remains unchanged. '
  'Embedded-camera metadata and external source-family linkage were not examined; no person was identified '
  'from appearance, and location, event, relationship or ownership claims were not authenticated. Primary '
  'date uncertain.'),
 ('EFTA00003199',
  None,
  None,
  1,
  'EFTA00003199',
  [1],
  [(1, 'EFTA00003199')],
  'Single-page photograph showing a person in an ornate interior; the full rendered source page was '
  'inspected at PDFium scale 1.8 for explicit date evidence. No supported capture, creation or source-record '
  'day was established. The EFTA footer is an identifier, not a date. Clothing, apparent events, visible '
  'locations/signs and file order do not establish a calendar day. No day was imported from another '
  'photograph, title sheet, log or external event timeline. Native sparse/garbled text remains unchanged. '
  'Embedded-camera metadata and external source-family linkage were not examined; no person was identified '
  'from appearance, and location, event, relationship or ownership claims were not authenticated. Primary '
  'date uncertain.'),
 ('EFTA00003207',
  None,
  None,
  1,
  'EFTA00003207',
  [1],
  [(1, 'EFTA00003207')],
  'Single-page photograph showing a person on a shopping street; the full rendered source page was inspected '
  'at PDFium scale 1.8 for explicit date evidence. No supported capture, creation or source-record day was '
  'established. The EFTA footer is an identifier, not a date. Clothing, apparent events, visible '
  'locations/signs and file order do not establish a calendar day. No day was imported from another '
  'photograph, title sheet, log or external event timeline. Native sparse/garbled text remains unchanged. '
  'Embedded-camera metadata and external source-family linkage were not examined; no person was identified '
  'from appearance, and location, event, relationship or ownership claims were not authenticated. Primary '
  'date uncertain.')]


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path,value):
    path.write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')


def main():
    if OUT.exists():
        raise ValueError('Frozen pass already exists; do not overwrite.')
    baseline=ROOT/'tmp/pre-backlog-dates10-pilot.json'
    if baseline.exists():
        raise ValueError('Baseline already exists; inspect before continuing.')
    base=read(BASE/'date-reviews.json');old=base['reviews'][:];before_sha=sha(BASE/'date-reviews.json')
    assert len(old)==83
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
            review_method='Codex full-page source-render/native-text comparison at PDFium scale 1.8. All seven pages of seven single-page photograph PDFs visually inspected for date evidence. No embedded-camera metadata, external linkage, independent authentication or native text repair.',
            timezone_policy='Use displayed source calendar day; no timezone inference or conversion.',
            reviewed_on='2026-12-21',inspected_pdf_pages=inspected,
            supporting_evidence=[dict(pdf_page=n,quote=q,native_text_sha256=hashlib.sha256(ex['pages'][n-1]['text'].encode()).hexdigest()) for n,q in anchors])
        validate_review(row,metric,ex);reviews.append(row)
        sources.append(dict(file_id=fid,dataset=metric['dataset'],pdf_pages=metric['page_count'],
            source_pdf_path=pdf.relative_to(ROOT).as_posix(),source_sha256=metric['sha256'],
            native_extraction_path=xp.relative_to(ROOT).as_posix(),native_extraction_sha256=sha(xp),
            page_text_sha256={str(p['page']):hashlib.sha256(p['text'].encode()).hexdigest() for p in ex['pages']},
            visually_inspected_pdf_pages=inspected,
            regional_pages=[]))
    # Validate all selected records before touching the consolidated metadata.
    OUT.mkdir();(OUT/'extractions').mkdir()
    shutil.copyfile(ROOT/'site-dist/data/pilot.json',baseline)
    base['reviews']=old+reviews
    base['scope']='Consolidated original-pilot primary-date reviews; prior entries preserved. Seven additional source-bound reviews with explicit page coverage on 2026-12-21; dated entries alone participate in primary-date filters.'
    write(BASE/'date-reviews.json',base)
    assert read(BASE/'date-reviews.json')['reviews'][:len(old)]==old
    shutil.copyfile(BASE/'date-reviews.json',OUT/'extractions/base-date-reviews.json')
    write(OUT/'date-reviews.json',dict(schema_version=1,reviewed_on='2026-12-21',
        scope='Seven existing single-page photograph PDFs / seven pages hash-bound and fully rendered for date inspection. All seven uncertain; no new acquisition or date propagation.',reviews=reviews))
    write(OUT/'review-sources.json',dict(schema_version=1,source_batch=BASE.relative_to(ROOT).as_posix(),
        reviewed_on='2026-12-21',backlog_checkpoint=BACKLOG.relative_to(ROOT).as_posix(),
        backlog_checkpoint_sha256=sha(BACKLOG),published_baseline_sha256=sha(baseline),
        prior_consolidated_date_reviews_sha256=before_sha,prior_review_count=len(old),
        consolidated_base_date_reviews_sha256=sha(BASE/'date-reviews.json'),source_files=sources,
        scope='New bounded metadata backup and private consolidated-date snapshot only. Original PDF/native files remain at their existing paths and in prior verified private R2 archives. Not a duplicate registered viewer batch. All seven native page hashes are provenance bindings, not visual-review coverage.'))
    print('Recorded seven photograph date reviews: all uncertain; prior 83 reviews preserved.')


if __name__=='__main__':
    main()
