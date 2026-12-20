"""Review outer-email dates without changing native text or correspondence records."""
import hashlib,json,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from viewer.server import validate_review
FOLDER=ROOT/'data/pilot/2026-12-20-wave-14'
DECISIONS={
 'EFTA02212885':('2017-04-24','Mon 4/24/2017 4: :56 PM','Outer Sent row visually confirms April 24, 2017. Native time digits are damaged and remain unchanged; day 24 makes numeric ordering unambiguous. Inline/forwarded dates and April 27 itinerary travel date are separate roles. This dates the outer email, not PDF assembly or completed travel.'),
 'EFTA02214101':('2017-05-22','Sent Mon 5/22/2017 3:08:07 PM','Outer Sent row visually confirms May 22, 2017; day 22 makes numeric ordering unambiguous. May 21 forwarded timestamp and May 22 inline quote remain separate occurrences. No identity, completed phone contact or unique-message authentication is inferred.'),
 'EFTA02215611':('2017-06-21','Sent Wed 6/21/2017 3:07:00 PM','Outer Sent row visually confirms June 21, 2017; day 21 makes numeric ordering unambiguous. The original-message date and same-day appointment reference are different roles. No appointment attendance, medical fact or redacted identity is independently established.'),
 'EFTA02217061':('2017-06-16','Sent Fri 6/16/2017 5:09:47 PM','Outer Sent row visually confirms June 16, 2017; day 16 makes numeric ordering unambiguous. Inline June 16, page-2 forwarded June 16/June 15 dates, and planned June 20/July 4 travel are separate roles. No completed travel or training participation is established.'),
 'EFTA02218279':(None,'August 14, 2017 3:00 PM : Email G schedule','Sparse schedule alert has no Sent or separately established issue/creation day. August 14, 2017 3:00 PM describes the scheduled event, not an email Sent timestamp or proven attendance. Primary document date remains uncertain; existing non-correspondence classification and redactions are retained.')}
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
def main():
 metrics=read(FOLDER/'metrics.json')['files'];downloads={r['file_id']:r for r in read(FOLDER/'downloads.json')['files']};quality={r['file_id']:r for r in read(FOLDER/'quality-review.json')['files']};reviews=[]
 for m in metrics:
  fid=m['file_id'];e=read(FOLDER/m['extraction_path']);day,quote,notes=DECISIONS[fid];text=e['pages'][0]['text'];h=hashlib.sha256(text.encode('utf-8')).hexdigest()
  assert hashlib.sha256((FOLDER/downloads[fid]['local_path']).read_bytes()).hexdigest()==m['sha256']==e['source_sha256']
  assert quality[fid]['inspected_page_text_sha256']['1']==h
  row=dict(file_id=fid,dataset=11,source_sha256=m['sha256'],status='dated' if day else 'uncertain',primary_date=day,date_type='email_sent' if day else None,precision='day' if day else None,evidence_page=1,evidence_quote=quote,notes=notes,review_method='Codex visual comparison of source PDF page 1 and exact native UTF-8 evidence, with existing bounded OCR findings; same-assistant editorial adjudication, not independent authentication.',timezone_policy='Use displayed source calendar day; no timezone inference or conversion.',inspected_pdf_pages=[1],supporting_evidence=[dict(pdf_page=1,quote=quote,native_text_sha256=h)])
  validate_review(row,m,e);reviews.append(row)
 write(FOLDER/'date-reviews.json',dict(schema_version=1,reviewed_on='2026-12-20',scope='Four outer-email Sent days; one uncertain schedule-alert document date. Five source pages; no native correction, new briefs or correspondence changes.',reviews=reviews))
 status=read(FOLDER/'processing-status.json');status['document_date_status']='four_dated_one_uncertain';status['remaining_review_items']=[s for s in status['remaining_review_items'] if not s.startswith('Primary dates unreviewed')];status['remaining_review_items'].append('Schedule alert primary date uncertain; scheduled-event time is not Sent metadata');write(FOLDER/'processing-status.json',status)
 path=ROOT/'data/pilot/viewer-batches.json';v=read(path);batch=next(b for b in v['batches'] if b['path']==FOLDER.relative_to(ROOT).as_posix())
 for name in ['date-reviews.json','processing-status.json']:batch['evidence_sha256'][name]=hashlib.sha256((FOLDER/name).read_bytes()).hexdigest()
 write(path,v);print('Validated four outer-email dates and one uncertain alert; source/native text preserved.')
if __name__=='__main__':main()
