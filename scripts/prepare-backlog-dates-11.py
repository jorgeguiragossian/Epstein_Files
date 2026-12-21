"""Record six completed redacted/packaging photograph primary-date reviews."""
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from viewer.server import validate_review

BASE = ROOT/'data/pilot/2026-11-01'
OUT = ROOT/'data/pilot/2026-12-21-backlog-dates-11'
BACKLOG = ROOT/'data/pilot/2026-12-21-backlog-dates-10-completion/date-review-backlog.json'
SPECS = [('EFTA00003380',
  None,
  None,
  1,
  'EFTA00003380',
  [1],
  [(1, 'EFTA00003380')],
  'Single-page PDF containing a redacted group photograph; full rendered page inspected at PDFium scale 1.8 '
  'for explicit date evidence. No supported capture, creation or source-record day was established. The EFTA '
  'footer is a page identifier, not a date. No person identified from appearance or hidden/redacted content '
  'reconstructed; no event, relationship, location or ownership claims authenticated. No day imported from a '
  'nearby file, external event timeline or another photograph. Embedded-camera metadata and external '
  'source-family linkage were not examined. Native text and redactions remain unchanged; primary date '
  'uncertain.'),
 ('EFTA00003441',
  None,
  None,
  1,
  'EFTA00003441',
  [1],
  [(1, 'EFTA00003441')],
  'Single-page PDF containing a redacted photograph; full rendered page inspected at PDFium scale 1.8 for '
  'explicit date evidence. No supported capture, creation or source-record day was established. The EFTA '
  'footer is a page identifier, not a date. No person identified from appearance or hidden/redacted content '
  'reconstructed; no event, relationship, location or ownership claims authenticated. No day imported from a '
  'nearby file, external event timeline or another photograph. Embedded-camera metadata and external '
  'source-family linkage were not examined. Native text and redactions remain unchanged; primary date '
  'uncertain.'),
 ('EFTA00008425',
  None,
  None,
  1,
  'EFTA00008425',
  [1],
  [(1, 'EFTA00008425')],
  'Single-page photograph showing stacked envelopes and a taped evidence package; full rendered page '
  'inspected at PDFium scale 1.8 for explicit date evidence. A magnified packaging-label crop was also '
  'inspected; glare/occlusion or handwriting prevents treating small label entries as a verified '
  'photographic timestamp. Packaging, laboratory, case and item identifiers are not camera timestamps or a '
  'supported issue day for this photograph. Any collection/handling/seal date on a pictured object would '
  'concern that component, not independently establish capture or creation of this PDF. No date propagated '
  'from the March 11, 2025 title sheet EFTA00008409 or neighboring file order. Embedded-camera metadata and '
  'external source-family linkage were not examined. No package opened, hidden content inferred, '
  'custody/authenticity certified or native text repaired; primary date uncertain.'),
 ('EFTA00008433',
  None,
  None,
  1,
  'EFTA00008433',
  [1],
  [(1, 'EFTA00008433')],
  'Single-page photograph showing a closed envelope; full rendered page inspected at PDFium scale 1.8 for '
  'explicit date evidence. Packaging, laboratory, case and item identifiers are not camera timestamps or a '
  'supported issue day for this photograph. Any collection/handling/seal date on a pictured object would '
  'concern that component, not independently establish capture or creation of this PDF. No date propagated '
  'from the March 11, 2025 title sheet EFTA00008409 or neighboring file order. Embedded-camera metadata and '
  'external source-family linkage were not examined. No package opened, hidden content inferred, '
  'custody/authenticity certified or native text repaired; primary date uncertain.'),
 ('EFTA00008449',
  None,
  None,
  1,
  'EFTA00008449',
  [1],
  [(1, 'EFTA00008449')],
  'Single-page photograph showing a taped evidence box with laboratory labels; full rendered page inspected '
  'at PDFium scale 1.8 for explicit date evidence. A magnified packaging-label crop was also inspected; '
  'glare/occlusion or handwriting prevents treating small label entries as a verified photographic '
  'timestamp. Packaging, laboratory, case and item identifiers are not camera timestamps or a supported '
  'issue day for this photograph. Any collection/handling/seal date on a pictured object would concern that '
  'component, not independently establish capture or creation of this PDF. No date propagated from the March '
  '11, 2025 title sheet EFTA00008409 or neighboring file order. Embedded-camera metadata and external '
  'source-family linkage were not examined. No package opened, hidden content inferred, custody/authenticity '
  'certified or native text repaired; primary date uncertain.'),
 ('EFTA00008457',
  None,
  None,
  1,
  'EFTA00008457',
  [1],
  [(1, 'EFTA00008457')],
  'Single-page photograph showing a closed envelope; full rendered page inspected at PDFium scale 1.8 for '
  'explicit date evidence. Packaging, laboratory, case and item identifiers are not camera timestamps or a '
  'supported issue day for this photograph. Any collection/handling/seal date on a pictured object would '
  'concern that component, not independently establish capture or creation of this PDF. No date propagated '
  'from the March 11, 2025 title sheet EFTA00008409 or neighboring file order. Embedded-camera metadata and '
  'external source-family linkage were not examined. No package opened, hidden content inferred, '
  'custody/authenticity certified or native text repaired; primary date uncertain.')]


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path,value):
    path.write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')


def main():
    if OUT.exists():
        raise ValueError('Frozen pass already exists; do not overwrite.')
    baseline=ROOT/'tmp/pre-backlog-dates11-pilot.json'
    if baseline.exists():
        raise ValueError('Baseline already exists; inspect before continuing.')
    base=read(BASE/'date-reviews.json');old=base['reviews'][:];before_sha=sha(BASE/'date-reviews.json')
    assert len(old)==90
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
            review_method='Codex full-page source-render/native-text comparison at PDFium scale 1.8. All six pages of six single-page photograph PDFs visually inspected for date evidence. Magnified packaging-label crops also inspected for EFTA00008425 and EFTA00008449. No embedded-camera metadata, external linkage, independent authentication or native text repair.',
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
    base['scope']='Consolidated original-pilot primary-date reviews; prior entries preserved. Six additional source-bound reviews with explicit page coverage on 2026-12-21; dated entries alone participate in primary-date filters.'
    write(BASE/'date-reviews.json',base)
    assert read(BASE/'date-reviews.json')['reviews'][:len(old)]==old
    shutil.copyfile(BASE/'date-reviews.json',OUT/'extractions/base-date-reviews.json')
    write(OUT/'date-reviews.json',dict(schema_version=1,reviewed_on='2026-12-21',
        scope='Six existing single-page photograph PDFs / six pages hash-bound and fully rendered for date inspection. All six uncertain; no new acquisition or date propagation.',reviews=reviews))
    write(OUT/'review-sources.json',dict(schema_version=1,source_batch=BASE.relative_to(ROOT).as_posix(),
        reviewed_on='2026-12-21',backlog_checkpoint=BACKLOG.relative_to(ROOT).as_posix(),
        backlog_checkpoint_sha256=sha(BACKLOG),published_baseline_sha256=sha(baseline),
        prior_consolidated_date_reviews_sha256=before_sha,prior_review_count=len(old),
        consolidated_base_date_reviews_sha256=sha(BASE/'date-reviews.json'),source_files=sources,
        scope='New bounded metadata backup and private consolidated-date snapshot only. Original PDF/native files remain at their existing paths and in prior verified private R2 archives. Not a duplicate registered viewer batch. All six native page hashes are provenance bindings, not visual-review coverage.'))
    print('Recorded six photograph date reviews: all uncertain; prior 90 reviews preserved.')


if __name__=='__main__':
    main()
