"""Review wave 17 primary source dates without changing native/correspondence text."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from viewer.server import validate_review
FOLDER=ROOT/'data/pilot/2026-12-20-wave-17'
DECISIONS={
 'EFTA00039190':('2016-11-23','report',1,'DATE: November 23, 2016','Printed program-statement issue DATE is November 23, 2016. Repeated footer and older rescinded-policy/reference dates are distinct. This dates the historical policy document, not current applicability, implementation or any individual event; five-of-eighteen-page acquisition content scope remains unchanged.'),
 'EFTA00065581':('2020-12-07','letter',2,'December 7, 2020','Letter on PDF page 2 displays December 7, 2020. Exhibit W divider on page 1 does not establish a separate filing, exhibit-assembly or receipt day. Use the substantive letter day for exploration; this does not authenticate author identity, relationships, character claims, innocence, guilt or a bail outcome.'),
 'EFTA00072577':('2019-10-09','email_sent',1,'Date: Wed, 09 Oct 2019 13:36:26 +0000','Outer email Date row establishes October 9, 2019. October 8 quoted request and July dates embedded in DOCX filenames are different roles. Attachment references do not acquire/authenticate their contents or establish production. Displayed outer calendar day retained without timezone conversion.'),
 'EFTA00077539':('2019-08-20','communication',1,'August 20, 2019','Subpoena DATED row and accompanying page-4 letter both display August 20, 2019; use this issue/communication day for the packet. September 10 demanded appearance, January 1 requested-record interval, 180-day preservation language and form revision are different roles. This is not a court-filing/order day or proof of service, production, appearance, compliance, legal status or wrongdoing.'),
 'EFTA00082123':('2019-08-13','email_sent',1,'Date: Tue, 13 Aug 2019 16:07:38 +0000','Outer email Date row establishes August 13, 2019. Same-day forwarded timestamp with AST label remains a separate source occurrence; no timezone conversion or unique-message inference. Interview/call/company and proposed-subpoena statements do not independently establish contacts, flight records or completed legal action.')}
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
def main():
 metrics=read(FOLDER/'metrics.json')['files'];downloads={r['file_id']:r for r in read(FOLDER/'downloads.json')['files']};quality={r['file_id']:r for r in read(FOLDER/'quality-review.json')['files']};reviews=[]
 for m in metrics:
  fid=m['file_id'];e=read(FOLDER/m['extraction_path']);day,role,page,quote,notes=DECISIONS[fid]
  assert hashlib.sha256((FOLDER/downloads[fid]['local_path']).read_bytes()).hexdigest()==m['sha256']==e['source_sha256']
  def evidence(n,q):
   h=hashlib.sha256(e['pages'][n-1]['text'].encode('utf-8')).hexdigest();assert quality[fid]['inspected_page_text_sha256'][str(n)]==h
   return dict(pdf_page=n,quote=q,native_text_sha256=h)
  support=[evidence(page,quote)]
  if fid=='EFTA00077539':support.extend([evidence(1,'Appearance Date: September 10, 2019'),evidence(4,'August 20, 2019')])
  row=dict(file_id=fid,dataset=9,source_sha256=m['sha256'],status='dated',primary_date=day,date_type=role,precision='day',evidence_page=page,evidence_quote=quote,notes=notes,review_method='Codex visual comparison of cited PDF source dates and exact native UTF-8 evidence; same-assistant editorial adjudication, not independent authentication or complete policy content review.',timezone_policy='Use displayed source calendar day; no timezone inference or conversion.',inspected_pdf_pages=sorted({r['pdf_page'] for r in support}),supporting_evidence=support)
  validate_review(row,m,e);reviews.append(row)
 write(FOLDER/'date-reviews.json',dict(schema_version=1,reviewed_on='2026-12-20',scope='Five primary days: policy issue, substantive exhibit letter, subpoena/letter communication and two outer emails. Native text, correspondence records and bounded content scope unchanged; no new briefs.',reviews=reviews))
 status=read(FOLDER/'processing-status.json');status['document_date_status']='five_dated';status['remaining_review_items']=[s for s in status['remaining_review_items'] if not s.startswith('Primary dates unreviewed')];status['remaining_review_items'].append('Primary days do not establish current policy, filing/service/appearance/compliance, quoted events or attachment contents');write(FOLDER/'processing-status.json',status)
 path=ROOT/'data/pilot/viewer-batches.json';v=read(path);batch=next(b for b in v['batches'] if b['path']==FOLDER.relative_to(ROOT).as_posix())
 for name in ['date-reviews.json','processing-status.json']:batch['evidence_sha256'][name]=hashlib.sha256((FOLDER/name).read_bytes()).hexdigest()
 write(path,v);print('Validated five primary dates with source/page evidence; policy scope and native text preserved.')
if __name__=='__main__':main()
