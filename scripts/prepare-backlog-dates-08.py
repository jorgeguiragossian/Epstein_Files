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
OUT = ROOT/'data/pilot/2026-12-21-backlog-dates-08'
BACKLOG = ROOT/'data/pilot/2026-12-21-backlog-dates-07-completion/date-review-backlog.json'
SPECS = [('EFTA00000001',
  '2019-07-06',
  'report',
  1,
  'DATE',
  [1],
  [(1, 'DATE')],
  'The source-visible DATE field reads 7/6/19 on an FBI photographic title sheet. Interpreted as July 6, '
  '2019 in the US form context; this is the title-sheet record day, used as a report date. It is not an '
  'independently verified camera-capture, creation or seizure timestamp and does not date neighboring '
  'photograph PDFs. Native DATE text is only a page anchor because handwriting recognition is unreliable. A '
  'private hash-pinned date-field crop supports the reading; native text and redactions remain unchanged.'),
 ('EFTA00003927',
  None,
  None,
  1,
  'WAS NOT',
  [1, 2],
  [(1, 'WAS NOT'), (2, 'EFTA00003928')],
  'Both PDF pages inspected: an ITEM WAS NOT SCANNED placeholder describing a photo frame, followed by a '
  'redacted frame photograph. The footer revision July 27, 2020 is a template/version marker, not a '
  'supported issue, capture or assembly day. The placeholder does not establish absence of the supplied '
  'second image or completeness of original-item digitization. No primary day supported; no redacted image '
  'or identity reconstructed.'),
 ('EFTA00008409',
  '2025-03-11',
  'report',
  1,
  'PHOTOGRAPHER',
  [1],
  [(1, 'PHOTOGRAPHER')],
  "The photographic title sheet's source-visible DATE field reads 3/11/2025, interpreted as March 11, 2025 "
  'using the US form convention, also visible in its 7-24-2017 form version. Used as the title-sheet '
  'record/report date, not an independently verified camera-capture, creation, seizure or location '
  'timestamp. The 2017 form version is separate. Native extraction omits the DATE field: PHOTOGRAPHER is '
  'only a page anchor. A private hash-pinned date-field crop supports the reading; no native repair or '
  'propagation to other photographs.'),
 ('EFTA00039025',
  None,
  None,
  1,
  'JUNE 2023',
  [1, 2, 127, 128],
  [(1, 'JUNE 2023'), (2, 'August 10, 2019'), (127, 'OIG Analysis:'), (128, 'OIG Analysis:')],
  'OIG report 23-085 displays JUNE 2023 on its cover, establishing a month but no day. No June 1 default or '
  'externally supplied release day is imported. July 6 and August 10, 2019 on the executive-summary page '
  'concern historical events, not the report issue day. Full PDF pages 1 and 2 and top/bottom 20% bands of '
  'pages 127 and 128 inspected; other 124 pages and the middle 60% of the two regional pages were outside '
  'visual scope. No day-level primary date supported in this scope; report assertions were not independently '
  'verified.'),
 ('EFTA02731465',
  None,
  None,
  1,
  'CONFIDENTIAL FOR ATTORNEY',
  [1, 2, 3, 4, 5, 6, 7, 8],
  [(1, 'CONFIDENTIAL FOR ATTORNEY'), (8, 'EFTA02731472')],
  'Personal-document packet: top and bottom 20% bands of all eight PDF pages inspected for headings and '
  'dates, with native text screened as date candidates only. Middle 60% of each page was outside visual '
  'scope. No supported issue or creation day found in inspected regions. Redacted birthday fields, relative '
  'ages, narrative events and confidentiality footers do not establish a day for the complete PDF. No '
  'birthday, author, identity, age timeline or hidden text reconstructed; primary date uncertain.')]


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path,value):
    path.write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')


def main():
    if OUT.exists():
        raise ValueError('Frozen pass already exists; do not overwrite.')
    baseline=ROOT/'tmp/pre-backlog-dates08-pilot.json'
    if baseline.exists():
        raise ValueError('Baseline already exists; inspect before continuing.')
    base=read(BASE/'date-reviews.json');old=base['reviews'][:];before_sha=sha(BASE/'date-reviews.json')
    assert len(old)==72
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
            review_method='Codex source-render/native-text comparison at PDFium scale 1.8. Six full pages and ten top/bottom 20% header/footer pairs across five PDFs; 16 pages/regions touched. All other pages and unrendered middle regions outside visual scope. Not complete 140-page content review or independent authentication.',
            timezone_policy='Use displayed source calendar day; no timezone inference or conversion.',
            reviewed_on='2026-12-21',inspected_pdf_pages=inspected,
            supporting_evidence=[dict(pdf_page=n,quote=q,native_text_sha256=hashlib.sha256(ex['pages'][n-1]['text'].encode()).hexdigest()) for n,q in anchors])
        validate_review(row,metric,ex);reviews.append(row)
        sources.append(dict(file_id=fid,dataset=metric['dataset'],pdf_pages=metric['page_count'],
            source_pdf_path=pdf.relative_to(ROOT).as_posix(),source_sha256=metric['sha256'],
            native_extraction_path=xp.relative_to(ROOT).as_posix(),native_extraction_sha256=sha(xp),
            page_text_sha256={str(p['page']):hashlib.sha256(p['text'].encode()).hexdigest() for p in ex['pages']},
            visually_inspected_pdf_pages=inspected,
            regional_pages=[dict(pdf_page=n,regions=['top 20%','bottom 20%']) for n in (inspected if fid=='EFTA02731465' else [127,128] if fid=='EFTA00039025' else [])]))
    # Validate all selected records before touching the consolidated metadata.
    OUT.mkdir();(OUT/'extractions').mkdir()
    (OUT/'cache').mkdir()
    import pypdfium2 as pdfium
    for fid,fraction,reading,day in [
        ('EFTA00000001',[.33,.295,.54,.365],'7/6/19','2019-07-06'),
        ('EFTA00008409',[.075,.14,.55,.265],'3/11/2025','2025-03-11')]:
        pdf=pdfium.PdfDocument(str(BASE/downloads[fid]['local_path']))
        page=pdf[0];bitmap=page.render(scale=1.8);image=bitmap.to_pil().convert('RGB');w,h=image.size
        crop=OUT/f'cache/{fid}-p1-date-field.png'
        image.crop(tuple(int(value*(w if i%2==0 else h)) for i,value in enumerate(fraction))).save(crop)
        bitmap.close();page.close();pdf.close()
        source=next(row for row in sources if row['file_id']==fid)
        source['visual_date_evidence']=dict(pdf_page=1,render_scale=1.8,crop_fraction=fraction,local_path=crop.relative_to(OUT).as_posix(),sha256=sha(crop),source_visible_reading=reading,normalized_day=day,scope='Photographic title-sheet DATE field only; no verified camera timestamp or propagation to neighboring files.')
    shutil.copyfile(ROOT/'site-dist/data/pilot.json',baseline)
    base['reviews']=old+reviews
    base['scope']='Consolidated original-pilot primary-date reviews; prior entries preserved. Five additional source-bound reviews with explicit page coverage on 2026-12-21; dated entries alone participate in primary-date filters.'
    write(BASE/'date-reviews.json',base)
    assert read(BASE/'date-reviews.json')['reviews'][:len(old)]==old
    shutil.copyfile(BASE/'date-reviews.json',OUT/'extractions/base-date-reviews.json')
    write(OUT/'date-reviews.json',dict(schema_version=1,reviewed_on='2026-12-21',
        scope='Five existing PDFs / 140 pages hash-bound. Six full pages and ten top/bottom 20% header/footer pairs visually inspected; not complete-document review. Two dated and three uncertain; no new acquisition.',reviews=reviews))
    write(OUT/'review-sources.json',dict(schema_version=1,source_batch=BASE.relative_to(ROOT).as_posix(),
        reviewed_on='2026-12-21',backlog_checkpoint=BACKLOG.relative_to(ROOT).as_posix(),
        backlog_checkpoint_sha256=sha(BACKLOG),published_baseline_sha256=sha(baseline),
        prior_consolidated_date_reviews_sha256=before_sha,prior_review_count=len(old),
        consolidated_base_date_reviews_sha256=sha(BASE/'date-reviews.json'),source_files=sources,
        scope='New bounded metadata backup, private consolidated-date snapshot and two source-date field crops only. Original PDF/native files remain at their existing paths and in prior verified private R2 archives. Not a duplicate registered viewer batch. All 140 native page hashes are provenance bindings, not visual-review coverage.'))
    print('Recorded five scoped reviews: two supported title-sheet record dates, three uncertain; prior 72 reviews preserved.')


if __name__=='__main__':
    main()
