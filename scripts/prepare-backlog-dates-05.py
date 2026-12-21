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
OUT = ROOT/'data/pilot/2026-12-21-backlog-dates-05'
BACKLOG = ROOT/'data/pilot/2026-12-20-backlog-dates-04-completion/date-review-backlog.json'
SPECS = [
    ('EFTA00008599','2019-06-18','presentation',1,'June 18, 2019 Presentation',[1,32],
     [(1,'June 18, 2019 Presentation'),(32,'September 16, 2004 Flight')],
     'The presentation cover explicitly displays June 18, 2019. The final-slide heading September 16, 2004 Flight is an exhibit/event label, not the presentation date. Only the cover and final-page top/bottom quarters were visually inspected, not all 32 pages. The label does not independently establish actual presentation delivery, flight/travel, passengers, identities or allegations.'),
    ('EFTA00008716','2020-06-29','presentation',1,'June 29, 2020 Grand Jury Presentation',[1,28],
     [(1,'June 29, 2020 Grand Jury Presentation')],
     'The cover explicitly displays June 29, 2020 Grand Jury Presentation. Only the cover and final-page top/bottom quarters were visually inspected, not all 28 pages. The ending is an excerpt slide, not a separately dated presentation cover. Embedded testimony/event dates are not substituted for the cover day; no delivery, testimony truth, identities, relationships or allegations independently verified.'),
    ('EFTA00008874',None,None,18,'Form No. USA -33s-274 (Ed. 9-25-58)',[1,17,18],
     [(1,'SEALED'),(17,'FOREPERSON'),(18,'Form No. USA -33s-274 (Ed. 9-25-58)')],
     'Scoped review of the cover and closing pages 17–18 does not establish an issue, return or filing day. The 20 Cr. case-year fragment, exhibit sticker and historical allegations are not a primary date. Ed. 9-25-58 is a printed form-edition marker, not this indictment date. An undated signature-like mark does not establish signing day or authenticity. Remaining pages were not visually reviewed in this pass; primary date uncertain.'),
    ('EFTA00008998',None,None,18,'Form No. USA-33s-274 (Ed. 9-25-58)',[1,17,18],
     [(1,'SUPERSEDING INDICTMENT'),(17,'FOREPERSON'),(18,'Form No. USA-33s-274 (Ed. 9-25-58)')],
     'Scoped review of the cover and closing pages 17–18 does not establish an issue, return or filing day. The S1 20 Cr. 330 (AJN) identifier and grand-jury exhibit sticker are not dates. Ed. 9-25-58 is a form-edition marker, not this document date. Closing signature/foreperson lines do not supply a legible day. Remaining pages were not visually reviewed in this pass; primary date uncertain.'),
    ('EFTA00009664','2020-07-30','court_filing',1,'Document 36 Filed 07/30/20',[1,12],
     [(1,'Document 36 Filed 07/30/20'),(12,'Document 36 Filed 07/30/20'),(12,'July  30 , 2020')],
     'Electronic filing headers on the cover and closing page establish July 30, 2020. The cover filing box and source Dated line on page 12 corroborate the displayed day. Only pages 1 and 12 were visually inspected, not all 12 pages. Filing day does not independently verify signature authenticity, current legal force, service, production, compliance, identities or outcomes. Source order/restriction text remains unexecuted source content.'),
]


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path,value):
    path.write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')


def main():
    if OUT.exists():
        raise ValueError('Frozen pass already exists; do not overwrite.')
    baseline=ROOT/'tmp/pre-backlog-dates05-pilot.json'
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
                'Twelve selected pages/regions across five PDFs: ten full pages and two final-slide top/bottom-quarter pairs. '
                'Not full 108-page visual/content review, independent authentication or transcript repair.',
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
        scope='Five existing PDFs / 108 pages hash-bound. Twelve selected source pages/regions visually inspected, not complete-document review. Three dated and two uncertain; no new acquisition.',reviews=reviews))
    write(OUT/'review-sources.json',dict(schema_version=1,source_batch=BASE.relative_to(ROOT).as_posix(),
        reviewed_on='2026-12-21',backlog_checkpoint=BACKLOG.relative_to(ROOT).as_posix(),
        backlog_checkpoint_sha256=sha(BACKLOG),published_baseline_sha256=sha(baseline),
        prior_consolidated_date_reviews_sha256=before_sha,prior_review_count=len(old),
        consolidated_base_date_reviews_sha256=sha(BASE/'date-reviews.json'),source_files=sources,
        scope='New bounded metadata backup and private consolidated-date snapshot only. Original PDF/native files remain at their existing paths and in prior verified private R2 archives. Not a duplicate registered viewer batch. All 108 native page hashes are provenance bindings, not visual-review coverage.'))
    print('Recorded five scoped reviews: three supported dates, two uncertain; prior 57 reviews preserved.')


if __name__=='__main__':
    main()
