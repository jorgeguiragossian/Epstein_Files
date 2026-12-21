"""Record the completed header/footer boundary review; no native text changes."""
import calendar
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
FOLDER=ROOT/'data/pilot/2026-12-21-reporting-period-pages'
SOURCE=ROOT/'data/pilot/2026-12-20-wave-23'
def read(path):return json.loads(path.read_text(encoding='utf-8'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    target=FOLDER/'review.json'
    if target.exists():raise SystemExit('Frozen boundary review already exists; do not overwrite it.')
    metric=next(r for r in read(SOURCE/'metrics.json')['files'] if r['file_id']=='EFTA01291697')
    item=next(r for r in read(SOURCE/'downloads.json')['files'] if r['file_id']=='EFTA01291697')
    assert sha(SOURCE/item['local_path'])==metric['sha256']
    extraction=read(SOURCE/metric['extraction_path'])
    # Explicitly reviewed source pagination: December through January, reversed in the PDF.
    ranges=[(12,1,9),(11,10,17),(10,18,25),(9,26,34),(8,35,42),(7,43,49),
            (6,50,58),(5,59,65),(4,66,72),(3,73,80),(2,81,87),(1,88,94)]
    components=[];evidence=[]
    for month,first,last in ranges:
        components.append(dict(role='statement_reporting_period',period_start=f'2015-{month:02d}-01',
            period_end=f'2015-{month:02d}-{calendar.monthrange(2015,month)[1]}',
            pdf_page_start=first,pdf_page_end=last))
        for number in range(first,last+1):
            evidence.append(dict(pdf_page=number,printed_page=number-first+1,printed_total=last-first+1,
                source_visible_pagination=f'Page {number-first+1} of {last-first+1}',
                native_text_sha256=hashlib.sha256(extraction['pages'][number-1]['text'].encode()).hexdigest()))
    review=dict(schema_version=1,reviewed_on='2026-12-21',
        method='Codex editorial source review of the top 18% and bottom 20% of every PDF page, rendered at scale 1.8. All 94 printed page-number/total pairs checked in order; repeated period headings and the twelve previously reviewed cover intervals compared. Page membership only, not full-page content, financial fields, identities or independent authentication.',
        date_role_source=dict(path='data/pilot/2026-12-20-wave-23/table-date-role-reviews.json',sha256=sha(SOURCE/'table-date-role-reviews.json')),
        reviews=[dict(file_id=metric['file_id'],source_sha256=metric['sha256'],pdf_pages=94,
            scope='Twelve contiguous monthly statement components covering PDF pages 1–94. Includes each component’s disclosures and terms. Source periods do not restrict individual transactions or establish a primary issue date. Native/OCR errors and prior quality-review limits remain unchanged.',
            components=components,page_evidence=evidence)])
    FOLDER.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(review,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    registry_path=ROOT/'data/pilot/viewer-batches.json';registry=read(registry_path)
    if 'reporting_period_page_scopes' in registry:raise ValueError('Page-scope overlay already registered.')
    registry['reporting_period_page_scopes']=dict(path=target.relative_to(ROOT).as_posix(),sha256=sha(target))
    registry_path.write_text(json.dumps(registry,indent=2)+'\n',encoding='utf-8')
    print('Recorded twelve source-checked components / 94 pagination observations; parent evidence preserved.')
if __name__=='__main__':main()
