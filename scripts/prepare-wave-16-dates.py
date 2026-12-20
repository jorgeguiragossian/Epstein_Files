"""Review outer email dates with source-bound evidence; preserve native text."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from viewer.server import validate_review
FOLDER=ROOT/'data/pilot/2026-12-20-wave-16'
DECISIONS={
 'EFTA02212889':('2017-05-18','Sent Thur 5/18/2017 4:49:16 PM','Outer Sent row visually confirms May 18, 2017; day 18 makes numeric ordering unambiguous. Proposed tomorrow meeting/departure times are different roles and do not prove attendance. Missing preceding recipient fields and native header damage remain unchanged.'),
 'EFTA02214100':('2017-05-29','Mon 5/29/2017 10:05:59 PM','Outer Sent row visually confirms May 29, 2017; day 29 makes numeric ordering unambiguous. Native labels/value are detached. Same-day inline quoted transmission, relative proposed work dates and 2016 date embedded in an attachment filename are separate; no attachment contents or completed travel/project activity independently verified.'),
 'EFTA02215608':('2017-06-13','Sent Tue 6/13/2017 5:18:18 PM','Outer Sent row visually confirms June 13, 2017; day 13 makes numeric ordering unambiguous. June 8 forwarded notification/delivery/generated/transit fields and June 5 ship day are separate roles, not this outer email day or verified delivery/contents. Native table and header damage remain unchanged.'),
 'EFTA02217059':('2017-06-20','Tue 6/20/2017 7:13:17 PM','Outer Sent row visually confirms June 20, 2017; day 20 makes numeric ordering unambiguous. Earlier same-day inline/forwarded timestamps, July 1/2 proposals and relative weekend references do not date completed travel or house use. Damaged From label, redactions and incomplete nested enumeration remain.'),
 'EFTA02218277':('2017-07-05','Sent Wed 7/5/2017 4:12:04 PM','Outer Sent row visually reads Wednesday 7/5/2017. Month/day reading as July 5 is supported by the explicit July 5, 2017 forwarded Date on the same page and matching weekday; quoted times remain separate and are not promoted as outer timestamps. No device ownership/usage, attachment reconstruction or participant identity authenticated.')}
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
def main():
 metrics=read(FOLDER/'metrics.json')['files'];downloads={r['file_id']:r for r in read(FOLDER/'downloads.json')['files']};quality={r['file_id']:r for r in read(FOLDER/'quality-review.json')['files']};reviews=[]
 for m in metrics:
  fid=m['file_id'];e=read(FOLDER/m['extraction_path']);day,quote,notes=DECISIONS[fid];h=hashlib.sha256(e['pages'][0]['text'].encode('utf-8')).hexdigest()
  assert hashlib.sha256((FOLDER/downloads[fid]['local_path']).read_bytes()).hexdigest()==m['sha256']==e['source_sha256'];assert quality[fid]['inspected_page_text_sha256']['1']==h
  support=[dict(pdf_page=1,quote=quote,native_text_sha256=h)]
  if fid=='EFTA02218277':support.append(dict(pdf_page=1,quote='Date: July 5, 2017 at 12:07:15 PM EDT',native_text_sha256=h))
  row=dict(file_id=fid,dataset=11,source_sha256=m['sha256'],status='dated',primary_date=day,date_type='email_sent',precision='day',evidence_page=1,evidence_quote=quote,notes=notes,review_method='Codex visual source-page/native UTF-8 comparison with existing bounded OCR findings; same-assistant editorial adjudication, not independent authentication.',timezone_policy='Use displayed source calendar day; no timezone inference or conversion.',inspected_pdf_pages=[1],supporting_evidence=support)
  validate_review(row,m,e);reviews.append(row)
 write(FOLDER/'date-reviews.json',dict(schema_version=1,reviewed_on='2026-12-20',scope='Five outer-email Sent days. Quoted/shipment/proposed-event/attachment-filename dates remain distinct; native text/correspondence unchanged; no new briefs.',reviews=reviews))
 status=read(FOLDER/'processing-status.json');status['document_date_status']='five_dated';status['remaining_review_items']=[s for s in status['remaining_review_items'] if not s.startswith('Primary dates unreviewed')];status['remaining_review_items'].append('Primary days date outer emails, not quoted messages, shipment events or proposed activities');write(FOLDER/'processing-status.json',status)
 path=ROOT/'data/pilot/viewer-batches.json';v=read(path);batch=next(b for b in v['batches'] if b['path']==FOLDER.relative_to(ROOT).as_posix())
 for name in ['date-reviews.json','processing-status.json']:batch['evidence_sha256'][name]=hashlib.sha256((FOLDER/name).read_bytes()).hexdigest()
 write(path,v);print('Validated five outer-email primary dates with source/page hashes; native text and parser records preserved.')
if __name__=='__main__':main()
