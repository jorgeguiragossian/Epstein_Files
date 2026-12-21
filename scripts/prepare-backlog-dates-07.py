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
OUT = ROOT/'data/pilot/2026-12-21-backlog-dates-07'
BACKLOG = ROOT/'data/pilot/2026-12-21-backlog-dates-06-completion/date-review-backlog.json'
SPECS = [('EFTA00009016',
  None,
  None,
  1,
  'Page 200',
  [1, 2, 99, 100],
  [(1, 'Page 200'), (100, 'Page 299')],
  'This PDF is a mid-transcript fragment carrying printed pages 200–299. Inspected PDF pages 1, 2, 99 and 100 do '
  'not establish a session or creation day. Dates mentioned in testimony concern other events; no day imported '
  'from neighboring file IDs or another transcript cover. Other 96 pages were not visually reviewed. Primary date '
  'uncertain; not an assessment of testimony truth, identity, completeness or legal outcome.'),
 ('EFTA00009116',
  None,
  None,
  113,
  'My commission expires:',
  [1, 9, 112, 113],
  [(1, 'Page 300'),
   (9, 'This is dated October 18'),
   (112, 'at 8:38 p.m.'),
   (113, 'My commission expires:'),
   (113, 'April 30, 2020')],
  'This fragment carries printed pages 300–412. On the inspected closing certificate, April 30, 2020 is '
  'explicitly the notary commission expiry, not the interview or certification day. October 18 on PDF page 9 '
  'refers to an email exhibit being discussed, not the session date. The 8:38 p.m. closing time on page 112 '
  'supplies no calendar day or timezone. Only pages 1, 9, 112 and 113 visually reviewed; no date borrowed from '
  'adjacent PDFs, external timelines or another cover. Primary uncertain.'),
 ('EFTA00009329',
  None,
  None,
  1,
  'Page 101',
  [1, 2, 98, 99],
  [(1, 'Page 101'), (98, 'October 26th'), (99, 'Page 199')],
  'This PDF is a mid-transcript fragment carrying printed pages 101–199. Inspected pages 1, 2, 98 and 99 provide '
  'no supported session or creation day. October 26th on page 98 is part of historical testimony context and '
  'lacks a session-date role. Page numbers, case history and neighboring file order do not date this fragment. '
  'Other 95 pages were not visually reviewed; primary uncertain.'),
 ('EFTA00009428',
  '2006-07-19',
  'report',
  1,
  'DATE',
  [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
  [(1, 'DATE'), (2, 'Page 2 of 11'), (11, 'Pagc I I of I I')],
  'All 12 PDF pages inspected: an electronic court-reporting witness log, ten numbered handwritten note pages and '
  'a sparse reverse. Repeated source-visible 7/19/06 in the witness-log rows and note headings supports July 19, '
  '2006 as the recorded-proceedings/log date, used here as a report date. This is a log/notes packet, not a '
  'verbatim transcript; no creation, assembly or filing day inferred. The 2005 form marker and 2005/2006 '
  'historical references are separate; source context supports the 2000s year interpretation. Earlier grand-jury '
  'instructions referenced as 4/25/06 do not change the log date. Native DATE/footer quotes only anchor the '
  'inspected pages because handwriting recognition is unreliable; no native replacement, identities, testimony '
  'assertions or signature authenticity verified.'),
 ('EFTA00009622',
  None,
  None,
  1,
  'MM03-TABLET 08-000007',
  [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
  [(1, 'MM03-TABLET 08-000007'), (10, 'MM03-TABLET 08-000016')],
  'All ten handwritten pages inspected. The first heading visibly labels GJ Test. with 7/19/2006, while page 10 '
  'contains a separate Control Call entry dated in 2005. These are component/event dates in a mixed notebook, not '
  'one established issue or assembly day for the complete PDF. Native handwriting/date omissions remain '
  'unchanged, with no recovered names, identifiers, complete transcription or verified call/relationship claims. '
  'Primary date uncertain.')]


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path,value):
    path.write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')


def main():
    if OUT.exists():
        raise ValueError('Frozen pass already exists; do not overwrite.')
    baseline=ROOT/'tmp/pre-backlog-dates07-pilot.json'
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
                'Thirty-four selected full source pages across five PDFs: twelve sampled transcript-fragment pages and all twenty-two log/notebook pages; all other pages outside visual scope. '
                'Not full 334-page visual/content review, independent authentication or transcript repair.',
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
    (OUT/'cache').mkdir()
    import pypdfium2 as pdfium
    pdf=pdfium.PdfDocument(str(BASE/downloads['EFTA00009428']['local_path']))
    page=pdf[1];bitmap=page.render(scale=1.8);image=bitmap.to_pil().convert('RGB');w,h=image.size
    crop=OUT/'cache/EFTA00009428-p2-date-header.png'
    image.crop((0,0,int(w*.6),int(h*.16))).save(crop)
    bitmap.close();page.close();pdf.close()
    source=next(row for row in sources if row['file_id']=='EFTA00009428')
    source['visual_date_evidence']=dict(pdf_page=2,render_scale=1.8,crop_fraction=[0,0,.6,.16],local_path=crop.relative_to(OUT).as_posix(),sha256=sha(crop),source_visible_reading='7/19/06',normalized_day='2006-07-19',scope='Header-date evidence only; full log/notes date review is recorded separately.')
    shutil.copyfile(ROOT/'site-dist/data/pilot.json',baseline)
    base['reviews']=old+reviews
    base['scope']='Consolidated original-pilot primary-date reviews; prior entries preserved. Five additional source-bound reviews with explicit page coverage on 2026-12-21; dated entries alone participate in primary-date filters.'
    write(BASE/'date-reviews.json',base)
    assert read(BASE/'date-reviews.json')['reviews'][:len(old)]==old
    shutil.copyfile(BASE/'date-reviews.json',OUT/'extractions/base-date-reviews.json')
    write(OUT/'date-reviews.json',dict(schema_version=1,reviewed_on='2026-12-21',
        scope='Five existing PDFs / 334 pages hash-bound. Thirty-four selected source pages visually inspected, not complete-document review. One dated and four uncertain; no new acquisition.',reviews=reviews))
    write(OUT/'review-sources.json',dict(schema_version=1,source_batch=BASE.relative_to(ROOT).as_posix(),
        reviewed_on='2026-12-21',backlog_checkpoint=BACKLOG.relative_to(ROOT).as_posix(),
        backlog_checkpoint_sha256=sha(BACKLOG),published_baseline_sha256=sha(baseline),
        prior_consolidated_date_reviews_sha256=before_sha,prior_review_count=len(old),
        consolidated_base_date_reviews_sha256=sha(BASE/'date-reviews.json'),source_files=sources,
        scope='New bounded metadata backup, private consolidated-date snapshot and one source-date header crop only. Original PDF/native files remain at their existing paths and in prior verified private R2 archives. Not a duplicate registered viewer batch. All 334 native page hashes are provenance bindings, not visual-review coverage.'))
    print('Recorded five scoped reviews: one supported record date, four uncertain; prior 67 reviews preserved.')


if __name__=='__main__':
    main()
