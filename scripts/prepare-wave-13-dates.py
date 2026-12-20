"""Review wave 13 date roles and reporting periods without repairing native text."""
import hashlib,importlib.util,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from viewer.server import validate_review
FOLDER=ROOT/'data/pilot/2026-12-20-wave-13'
def read(path):return json.loads(path.read_text(encoding='utf-8'))
def write(path,value):path.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
def digest(value):return hashlib.sha256(value).hexdigest()

NOTES={
'EFTA01262791':'Compound PDF contains an application dated December 31, 2019 and an order with crossed-out December 31 text and a visible JAN 02 2020 stamp. These are distinct components/events; no single primary date assigned to the combined file. Form-version footers are separate. Native/OCR date damage remains unchanged; no authenticated signature or legal-status finding.',
'EFTA01280448':'Cheque face has handwritten numeric date with unresolved month/day reading and native/OCR omissions. Cheque number is not a date. Reverse endorsement does not establish settlement, deposit completion or a single whole-record issue day. No primary date or party identity inferred.',
'EFTA01282042':'Handwritten signing-date area is not reliably captured and is not normalized here. December 2011/12.2011 identifies the printed form revision, not this signing day. No primary date, signature authentication or redacted identifier inferred.',
'EFTA01285837':'Visible November 1–30, 2015 statement reporting period is reviewed separately. Ending balance as-of day and row transaction dates do not establish a separately stated issue/creation day. Primary date remains uncertain; table/amount errors and redactions remain.',
'EFTA01288148':'Visible December 1–31, 2018 statement reporting period is reviewed separately. As-of balances, year-to-date interest and transaction dates are different roles; no separately established statement issue/creation day. Primary date remains uncertain and financial recognition errors are preserved.'}

def main():
 metrics=read(FOLDER/'metrics.json')['files'];downloads={r['file_id']:r for r in read(FOLDER/'downloads.json')['files']};reviews=[];roles=[]
 for m in metrics:
  key=m['file_id'];e=read(FOLDER/m['extraction_path']);pages=e['pages'];text=pages[0]['text']
  assert digest((FOLDER/downloads[key]['local_path']).read_bytes())==m['sha256']==e['source_sha256']
  page=4 if key=='EFTA01262791' else 1
  quote={'EFTA01262791':'December 31, 2019','EFTA01280448':text.strip(),'EFTA01282042':'Form W-9 (Rev. 12.2011)','EFTA01285837':'November I. 2015 to November 30. 2015','EFTA01288148':'December 1. 2018 to December 31. 2018'}[key]
  support=[dict(pdf_page=page,quote=quote,native_text_sha256=digest(pages[page-1]['text'].encode('utf-8')))]
  if key=='EFTA01262791':support.append(dict(pdf_page=7,quote='Wifst 0 2 2020.',native_text_sha256=digest(pages[6]['text'].encode('utf-8'))))
  row=dict(file_id=key,dataset=10,source_sha256=m['sha256'],status='uncertain',primary_date=None,date_type=None,precision=None,evidence_page=page,evidence_quote=quote,notes=NOTES[key],review_method='Codex source-render/native UTF-8 date-role comparison with existing bounded OCR findings; editorial adjudication, not independent authentication.',timezone_policy='No inferred timezone or date conversion.',inspected_pdf_pages=sorted({x['pdf_page'] for x in support}),supporting_evidence=support)
  validate_review(row,m,e);reviews.append(row)
  observations=[]
  if key=='EFTA01262791':
   observations=[dict(role='application_signature_date',pdf_page=4,native_quote='December 31, 2019',normalized_day='2019-12-31',note='Application date only; distinct from order stamp, no primary date assigned.'),dict(role='court_order_signature_date',pdf_page=7,native_quote='Wifst 0 2 2020.',normalized_day='2020-01-02',note='Editorial source reading of visible JAN 02 2020 stamp beside order signature; native quote is damaged and preserved. Crossed-out printed date is not used. No signature authentication or primary-date assignment.'),dict(role='form_version_marker',pdf_page=7,native_quote='2017.02.06',excluded_from_primary_assignment=True)]
  elif key=='EFTA01280448':observations=[dict(role='handwritten_date_unresolved',pdf_page=1,native_quote=text.strip(),note='Native page context is quoted because handwriting is not faithfully extracted. No normalized date, identity or verified payment accepted.')]
  elif key=='EFTA01282042':observations=[dict(role='form_version_marker',pdf_page=1,native_quote='Form W-9 (Rev. 12.2011)',excluded_from_primary_assignment=True),dict(role='handwritten_date_unresolved',pdf_page=1,native_quote='Date a',note='Native Date-label fragment; handwritten signing date is absent/errorful. No normalized signing day accepted.')]
  else:
   start,end=('2015-11-01','2015-11-30') if key=='EFTA01285837' else ('2018-12-01','2018-12-31')
   observations=[dict(role='statement_reporting_period',pdf_page=1,native_quote=quote,period_start=start,period_end=end,note='Source-checked statement interval only. Period overlap selects all pages for exploration, not individual transaction rows; this does not assign a primary issue date or verify financial figures.')]
  roles.append(dict(file_id=key,source_sha256=m['sha256'],layout_status='source_checked_date_roles_native_unchanged',notes=NOTES[key],reviewer='Codex',reviewed_on='2026-12-20',page_evidence=[dict(pdf_page=i+1,native_text_sha256=digest(p['text'].encode('utf-8'))) for i,p in enumerate(pages)],date_observations=observations,layout_evidence=[],eligibility=dict(structured_ledger=False,verified_transactions=False,identity_inference=False,primary_date_assignment=False)))
 write(FOLDER/'date-reviews.json',dict(schema_version=1,reviewed_on='2026-12-20',scope='Five uncertain primary dates; component/signing/template/reporting/as-of/row dates kept separate. No corrected native text or new briefs.',reviews=reviews))
 write(FOLDER/'table-date-role-reviews.json',dict(schema_version=1,reviewed_on='2026-12-20',method='Codex source comparison across all 17 PDF pages in acquisition/OCR/date-role passes, including three additional application/order pages. Layout/date-role scope only; not cell-by-cell financial verification, independent authentication or complete content analysis.',scope='Separate auxiliary date roles and two statement reporting periods; native text preserved, all five primary dates uncertain.',reviews=roles))
 spec=importlib.util.spec_from_file_location('date_role_check',ROOT/'scripts/check-table-date-review.py');checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker);result=checker.validate(FOLDER)
 status=read(FOLDER/'processing-status.json');status['document_date_status']='five_uncertain';status['reviewed_reporting_period_documents']=2;status['remaining_review_items']=[s for s in status['remaining_review_items'] if s!='Primary dates and reporting periods await separate review'];status['remaining_review_items'].append('All five primary dates remain uncertain; reviewed statement periods do not verify transaction rows');write(FOLDER/'processing-status.json',status)
 path=ROOT/'data/pilot/viewer-batches.json';registry=read(path);batch=next(b for b in registry['batches'] if b['path']==FOLDER.relative_to(ROOT).as_posix());batch['date_role_mode']='table_date_roles_v1'
 for name in ('date-reviews.json','table-date-role-reviews.json','processing-status.json'):batch['evidence_sha256'][name]=digest((FOLDER/name).read_bytes())
 write(path,registry);print(json.dumps(result));print('Validated five uncertain primary dates and two separate reviewed statement periods; native text unchanged.')

if __name__=='__main__':main()
