"""Package21published native pages for a user-managed hosted-search trial; no upload."""
import json
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from chatbot.collection import COHORT,digest,encode,load_published,prepare

def main():
    bundle,sha=load_published();prepared=prepare(bundle,COHORT)
    folder=ROOT/'tmp/chatbot-search-trial';files=folder/'files';files.mkdir(parents=True,exist_ok=True)
    pages=[]
    for row in prepared['pages']:
        name=f'{row["document_id"]}-p{row["pdf_page"]:04d}-{row["native_text_sha256"][:12]}.txt'
        raw=row['text'].encode('utf-8');(files/name).write_bytes(raw)
        pages.append({**row,'filename':name,'bytes':len(raw),'file_sha256':digest(raw)})
    expected={p['filename'] for p in pages}
    if {p.name for p in files.iterdir()}!=expected:
        raise ValueError('Unexpected files in upload folder; inspect rather than deleting automatically.')
    archive=folder/'epstein-chat-search-trial.zip'
    with ZipFile(archive,'w') as z:
        for page in pages:
            info=ZipInfo(page['filename'],date_time=(1980,1,1,0,0,0));info.compress_type=ZIP_DEFLATED
            z.writestr(info,page['text'].encode('utf-8'))
    package={'schema_version':1,'scope':'Five-document trial only;21native pages,24catalogedPDFpages. Three sparse pages remain unavailable to search. Not full265PDFpilot coverage.',
        'published_bundle_sha256':sha,'document_count':5,'cataloged_pages':24,
        'documents':[{'document_id':d['document_id'],'pdf_pages':d['pdf_pages'],'exported_pages':d['exported_pages'],'date_status':d['editorial']['date_review']['status']} for d in prepared['documents']],
        'pages':pages}
    (ROOT/'chatbot/trial-package.json').write_bytes(encode(package))
    review={'schema_version':1,'source_bundle_sha256':sha,'files':[{k:p[k] for k in ['filename','bytes','file_sha256','document_id','pdf_page']} for p in pages],
        'file_count':len(pages),'native_text_bytes':sum(p['bytes'] for p in pages),
        'zip_bytes':archive.stat().st_size,'zip_sha256':digest(archive.read_bytes()),
        'upload_scope':'Already public native text only; no original PDFs, private OCR, secrets or editorial annotations in uploaded text files.',
        'provider_state':'Not uploaded. No hosted index or paid request created by this builder.',
        'retention':'Set store expiry if available; delete trial store and uploaded Files after testing. Store deletion/expiry alone does not promise deletion of underlying Files.'}
    (ROOT/'chatbot/hosted-trial-upload-manifest.json').write_text(json.dumps(review,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in review.items() if k!='files'},indent=2))

if __name__=='__main__':main()
