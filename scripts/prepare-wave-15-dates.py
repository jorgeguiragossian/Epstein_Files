"""Review wave 15 report/outer-email dates while preserving native evidence."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from viewer.server import validate_review
FOLDER=ROOT/'data/pilot/2026-12-20-wave-15'
DECISIONS={
 'EFTA02730271':('2022-03-21','report','21 Mardi 2022','Source report header reads 21 March 2022; the native month is damaged and preserved. This is the report day, not the October 2021 template effective/approval marker, source collection interval, January 19, 2022 current-as-of statement or cited interview/event dates. Source allegations and associations are not independently verified.'),
 'EFTA02731484':('2023-07-21','email_sent','Friday. July 21. 2023 10:04 PM','Outer Sent row visually confirms July 21, 2023. The forwarded 9:55 PM transmission and linked reporting are separate source material, not proof of payment, wrongdoing or completed contact. No timezone or identity inferred.'),
 'EFTA02731630':('2024-03-05','email_sent','uesclay. Marcn 5, Lue4 iv:','Source outer Sent row reads Tuesday, March 5, 2024 10:52 AM; native recognition is severely damaged and remains unchanged. Primary day is a direct visual source reading, not automatic OCR repair or borrowing a quoted timestamp. March 4 quoted transmissions and proposed noon call are different roles; no completed meeting/contact or attachment authentication.'),
 'EFTA02731729':('2021-08-17','email_sent','I ues ay. AUQUSt 17, 2021 4:','Source outer Sent row reads Tuesday, August 17, 2021 4:22 PM; native text is damaged and preserved. The same-day memo/call heading corroborates context but is not substituted for the Sent row. August 16/11/9 quoted dates and alleged historical events are separate. Proffer/memo allegations remain attributed statements, not verified findings.'),
 'EFTA02858495':('2019-10-22','report','10/22/2019','Source Date of entry row establishes October 22, 2019 as the report-record day used for primary exploration. This explicitly dates entry, not the October 16 interview, October 21 drafting, underlying alleged events, PDF assembly or form revision. Day 22 makes month/day ordering unambiguous. Interview allegations and historical office titles remain source content, not verified findings or current-office assertions.')}
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
def main():
 metrics=read(FOLDER/'metrics.json')['files'];downloads={r['file_id']:r for r in read(FOLDER/'downloads.json')['files']};quality={r['file_id']:r for r in read(FOLDER/'quality-review.json')['files']};reviews=[]
 for m in metrics:
  fid=m['file_id'];e=read(FOLDER/m['extraction_path']);day,role,quote,notes=DECISIONS[fid]
  assert hashlib.sha256((FOLDER/downloads[fid]['local_path']).read_bytes()).hexdigest()==m['sha256']==e['source_sha256']
  def evidence(n,q):
   h=hashlib.sha256(e['pages'][n-1]['text'].encode('utf-8')).hexdigest();assert quality[fid]['inspected_page_text_sha256'][str(n)]==h
   return dict(pdf_page=n,quote=q,native_text_sha256=h)
  support=[evidence(1,quote)]
  if fid=='EFTA02730271':support.extend([evidence(1,'as of 1 October 2021'),evidence(3,'The reporting was current as of 19 January 2022.')])
  if fid=='EFTA02858495':support.extend([evidence(1,'10/16/2019'),evidence(1,'10/21/2019')])
  if fid=='EFTA02731729':support.append(evidence(1,'8/17/21 Call with Jeanne Christensen'))
  row=dict(file_id=fid,dataset=12,source_sha256=m['sha256'],status='dated',primary_date=day,date_type=role,precision='day',evidence_page=1,evidence_quote=quote,notes=notes,review_method='Codex visual comparison of cited source PDF dates and exact native UTF-8 evidence with existing bounded OCR findings; same-assistant editorial date adjudication, not independent authentication.',timezone_policy='Use displayed source calendar day; no timezone inference or conversion.',inspected_pdf_pages=sorted({s['pdf_page'] for s in support}),supporting_evidence=support)
  validate_review(row,m,e);reviews.append(row)
 write(FOLDER/'date-reviews.json',dict(schema_version=1,reviewed_on='2026-12-20',scope='Five primary days: three outer email Sent dates, one printed report day and one explicitly labeled report entry day. Native text, correspondence records and allegation attribution unchanged; no new briefs.',reviews=reviews))
 status=read(FOLDER/'processing-status.json');status['document_date_status']='five_dated';status['remaining_review_items']=[s for s in status['remaining_review_items'] if not s.startswith('Primary dates unreviewed')];status['remaining_review_items'].append('Primary dates are report/entry/outer-Sent days, not verification of alleged events or quoted transmissions');write(FOLDER/'processing-status.json',status)
 path=ROOT/'data/pilot/viewer-batches.json';v=read(path);batch=next(b for b in v['batches'] if b['path']==FOLDER.relative_to(ROOT).as_posix())
 for name in ['date-reviews.json','processing-status.json']:batch['evidence_sha256'][name]=hashlib.sha256((FOLDER/name).read_bytes()).hexdigest()
 write(path,v);print('Validated five primary dates with exact native/page/source evidence; no text or parser repairs.')
if __name__=='__main__':main()
