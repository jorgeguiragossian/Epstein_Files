"""Record four final scoped packet primary-date reviews."""
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from viewer.server import validate_review

BASE = ROOT/'data/pilot/2026-11-01'
OUT = ROOT/'data/pilot/2026-12-21-backlog-dates-12'
BACKLOG = ROOT/'data/pilot/2026-12-21-backlog-dates-11-completion/date-review-backlog.json'
SPECS = [('EFTA00004105',
  None,
  None,
  1,
  'EFTA00004105',
  [1, 2, 51, 52],
  [(1, 'EFTA00004105'), (52, 'NOT')],
  'Image packet with a numbered cover and withheld-item placeholder. Top 25% and bottom 20% bands of PDF '
  'pages 1, 2, 51 and 52 inspected; other 48 pages and middle 55% of selected pages outside visual scope. '
  'The cover identifier 05-1024 does not establish a calendar day. March 10, 2025 on the final placeholder '
  'is explicitly a template revision, not a capture, compilation or issue day. No primary day supported in '
  'this scope. No image identities, hidden/redacted content or underlying withheld material reconstructed; '
  'native text unchanged.'),
 ('EFTA00004250',
  None,
  None,
  1,
  'EFTA00004250',
  [1, 2, 97, 98],
  [(1, 'EFTA00004250'), (2, 'DSCF0037_1.TIF'), (97, 'WAS NOT'), (98, 'EFTA00004347')],
  'Image/contact-sheet/media packet. Top 25% and bottom 20% bands of pages 1, 2, 97 and 98 inspected; other '
  '94 pages and middle 55% of selected pages outside visual scope. File names and a pictured disc do not '
  'establish capture or compilation dates. July 27, 2020 on the missing-scan placeholder is explicitly a '
  'template revision. No primary day supported; no hidden content, unscanned item contents, identities or '
  'locations reconstructed or authenticated, and no neighboring source date borrowed. Native text '
  'unchanged.'),
 ('EFTA00005878',
  None,
  None,
  1,
  'EFTA00005878',
  [1, 2, 20, 21],
  [(1, 'EFTA00005878'), (2, 'EFTA00005879'), (21, 'EFTA00005898')],
  'Redacted file-folder packet: full PDF page 1 inspected, plus top 25% and bottom 20% bands of pages 2, 20 '
  'and 21. Other 17 pages and middle 55% of three regional pages outside visual scope. The cover contains a '
  'received note with a visible partial 3/19, but no unredacted supported year or complete day; no year '
  'inferred from other numbers, a vehicle reference, file sequence or redacted text. Other sampled regions '
  'are redacted. No complete primary day supported; no hidden identities/content reconstructed, custody '
  'authenticated or native text repaired.'),
 ('EFTA02731260',
  None,
  None,
  2,
  'MAY 10, 2012',
  [1, 2, 37, 40, 59, 80, 81],
  [(1, 'SHEET'), (2, 'MAY 10, 2012'), (37, 'June 141h, 2012'), (81, 'EFTA02731340')],
  'Mixed notebook/insert packet: top 25% and bottom 20% bands of pages 1, 2, 37, 40, 59, 80 and 81 '
  'inspected; other 74 pages and middle 55% of selected pages outside visual scope. Printed inserts dated '
  'May 10 and June 14, 2012 and separate handwritten June/July 2012 entries are component dates, not one '
  'established issue, creation or assembly day for the entire PDF. The cover manufacturer copyright is also '
  'not an issue day. No first/last-entry date or invented range promoted to primary date; handwriting/native '
  'date discrepancies remain unchanged. No author, personal history, identity or source assertions '
  'authenticated; primary uncertain.')]


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path,value):
    path.write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')


def main():
    if OUT.exists():
        raise ValueError('Frozen pass already exists; do not overwrite.')
    baseline=ROOT/'tmp/pre-backlog-dates12-pilot.json'
    if baseline.exists():
        raise ValueError('Baseline already exists; inspect before continuing.')
    base=read(BASE/'date-reviews.json');old=base['reviews'][:];before_sha=sha(BASE/'date-reviews.json')
    assert len(old)==96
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
            review_method='Codex PDFium scale 1.8 source-render/native-text comparison. One full page and eighteen top25%/bottom20% pairs across four PDFs;19pages touched of252. Other233pages and middle55% of regional pages outside visual scope. Not complete-document content review, independent authentication or native repair.',
            timezone_policy='Use displayed source calendar day; no timezone inference or conversion.',
            reviewed_on='2026-12-21',inspected_pdf_pages=inspected,
            supporting_evidence=[dict(pdf_page=n,quote=q,native_text_sha256=hashlib.sha256(ex['pages'][n-1]['text'].encode()).hexdigest()) for n,q in anchors])
        validate_review(row,metric,ex);reviews.append(row)
        sources.append(dict(file_id=fid,dataset=metric['dataset'],pdf_pages=metric['page_count'],
            source_pdf_path=pdf.relative_to(ROOT).as_posix(),source_sha256=metric['sha256'],
            native_extraction_path=xp.relative_to(ROOT).as_posix(),native_extraction_sha256=sha(xp),
            page_text_sha256={str(p['page']):hashlib.sha256(p['text'].encode()).hexdigest() for p in ex['pages']},
            visually_inspected_pdf_pages=inspected,
            regional_pages=[dict(pdf_page=n,regions=['top 25%','bottom 20%']) for n in inspected if not (fid=='EFTA00005878' and n==1)]))
    # Validate all selected records before touching the consolidated metadata.
    OUT.mkdir();(OUT/'extractions').mkdir()
    shutil.copyfile(ROOT/'site-dist/data/pilot.json',baseline)
    base['reviews']=old+reviews
    base['scope']='Consolidated original-pilot primary-date reviews; prior entries preserved. Four additional source-bound reviews with explicit page coverage on 2026-12-21; dated entries alone participate in primary-date filters.'
    write(BASE/'date-reviews.json',base)
    assert read(BASE/'date-reviews.json')['reviews'][:len(old)]==old
    shutil.copyfile(BASE/'date-reviews.json',OUT/'extractions/base-date-reviews.json')
    write(OUT/'date-reviews.json',dict(schema_version=1,reviewed_on='2026-12-21',
        scope='Four existing packets / 252 pages hash-bound. One full page and eighteen header/footer pairs inspected;19pages touched,not full-document review. All four uncertain; no new acquisition.',reviews=reviews))
    write(OUT/'review-sources.json',dict(schema_version=1,source_batch=BASE.relative_to(ROOT).as_posix(),
        reviewed_on='2026-12-21',backlog_checkpoint=BACKLOG.relative_to(ROOT).as_posix(),
        backlog_checkpoint_sha256=sha(BACKLOG),published_baseline_sha256=sha(baseline),
        prior_consolidated_date_reviews_sha256=before_sha,prior_review_count=len(old),
        consolidated_base_date_reviews_sha256=sha(BASE/'date-reviews.json'),source_files=sources,
        scope='New bounded metadata backup and private consolidated-date snapshot only. Original PDF/native files remain at their existing paths and in prior verified private R2 archives. Not a duplicate registered viewer batch. All 252 native page hashes are provenance bindings, not visual-review coverage.'))
    print('Recorded four scoped packet date reviews: all uncertain; prior 96 reviews preserved.')


if __name__=='__main__':
    main()
