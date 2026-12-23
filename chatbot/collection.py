"""Offline published-text export and lexical retrieval baseline. No network or model calls."""
import hashlib
import json
import re
import sqlite3
from datetime import date
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
COHORT=('EFTA00064578','EFTA00009658','EFTA01280951','EFTA01263093','EFTA00000017')
STOP=set('a an and are as at be by can could did do does for from has have how i in is it its of on or that the their these this to was were what when where which who why with would'.split())

def digest(data):
    return hashlib.sha256(data).hexdigest()

def encode(value):
    return (json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode('utf-8')

def text_screen(text):
    without_stamp=re.sub(r'\bEFTA\d{8}\b',' ',text)
    count=len(re.findall(r"[A-Za-z]+(?:[’'][A-Za-z]+)*",without_stamp))
    return count,'substantial' if count>=60 else 'limited' if count>=20 else 'sparse'

def load_published(bundle_path=ROOT/'site-dist/data/pilot.json'):
    raw=Path(bundle_path).read_bytes()
    inventory=json.loads((ROOT/'chatbot/collection-text-coverage.json').read_text(encoding='utf-8'))
    if digest(raw)!=inventory['published_bundle_sha256']:
        raise ValueError('Published baseline changed; review the source pin before export.')
    bundle=json.loads(raw)
    if len(bundle['documents'])!=inventory['documents']:
        raise ValueError('Published document count changed.')
    return bundle,digest(raw)

def prepare(bundle,selected_ids=None):
    available=bundle['documents']
    selected=set(available if selected_ids is None else selected_ids)
    if not selected or not selected<=available.keys():
        raise ValueError('Selection must name existing documents.')
    documents=[];coverage=[];pages=[]
    for fid in sorted(selected,key=lambda fid:(available[fid]['dataset'],fid)):
        d=available[fid]
        if d['id']!=fid or d['page_count']!=len(d['pages']):
            raise ValueError('Invalid source document/page mapping.')
        if not re.fullmatch(r'EFTA\d{8}',fid) or not re.fullmatch(r'[0-9a-f]{64}',d['sha256']):
            raise ValueError('Invalid source identity.')
        if d['url']!=f'https://www.justice.gov/epstein/files/DataSet%20{d["dataset"]}/{fid}.pdf':
            raise ValueError('Unexpected source URL.')
        doc={'document_id':fid,'dataset':d['dataset'],'pdf_pages':d['page_count'],'source_url':d['url'],
            'source_pdf_sha256':d['sha256'],'editorial':{'date_review':d['date_review'],
            'source_quality_review':d.get('source_quality_review')},'exported_pages':0,'screened_out_pages':0}
        for number,page in enumerate(d['pages'],1):
            if number!=page['number'] or not isinstance(page['text'],str):
                raise ValueError('Nonsequential pages or missing native text.')
            text=page['text'];sha=digest(text.encode('utf-8'));count,tier=text_screen(text)
            key=f'{fid}:p{number}:{d["sha256"][:12]}:{sha[:12]}'
            mapping={'id':key,'document_id':fid,'dataset':d['dataset'],'pdf_page':number,
                'source_pdf_sha256':d['sha256'],'native_text_sha256':sha,'alphabetic_tokens':count,
                'text_tier':tier,'native_low_text':bool(page['low_text']),
                'indexable_by_text_screen':count>=20,
                'viewer_url':f'https://jorgeguiragossian.github.io/Epstein_Files/?doc={fid}&pdfpage={number}',
                'source_url':f'{d["url"]}#page={number}'}
            coverage.append(mapping)
            if count>=20:
                pages.append({**mapping,'text_layer':'published_native_extraction','text':text})
                doc['exported_pages']+=1
            else:doc['screened_out_pages']+=1
        documents.append(doc)
    return {'documents':documents,'coverage':coverage,'pages':pages}

def export(prepared,directory,bundle_sha,scope):
    directory=Path(directory).resolve()
    if not directory.is_relative_to((ROOT/'tmp').resolve()):
        raise ValueError('Export destination must stay inside workspace tmp.')
    directory.mkdir(parents=True,exist_ok=True)
    payloads={'documents.json':encode({'schema_version':1,'scope':scope,'documents':prepared['documents']}),
        'page-coverage.jsonl':b''.join(encode(row) for row in prepared['coverage']),
        'native-pages.jsonl':b''.join(encode(row) for row in prepared['pages'])}
    manifest={'schema_version':1,'scope':scope,'published_bundle_sha256':bundle_sha,
        'document_count':len(prepared['documents']),'cataloged_pdf_pages':len(prepared['coverage']),
        'exported_native_pages':len(prepared['pages']),
        'screened_out_pages':len(prepared['coverage'])-len(prepared['pages']),
        'documents_without_exported_text':sum(not d['exported_pages'] for d in prepared['documents']),
        'policy':'At least20alphabetic tokens after EFTA-footer removal. Screening only,not OCR-quality validation. No native text repair. Editorial annotations stored separately in catalog. All selected metadata retained regardless of date uncertainty.',
        'publication':'Local offline artifacts only; no provider upload, hosted index or paid API request.',
        'files':{name:{'bytes':len(raw),'sha256':digest(raw)} for name,raw in payloads.items()}}
    for name,raw in payloads.items():
        target=directory/name;temporary=directory/(name+'.pending');temporary.write_bytes(raw);temporary.replace(target)
    (directory/'manifest.json').write_bytes(encode(manifest))
    return manifest

def build_lexical_index(prepared):
    connection=sqlite3.connect(':memory:')
    connection.row_factory=sqlite3.Row
    connection.execute('CREATE TABLE pages (id TEXT,document_id TEXT,dataset INTEGER,pdf_page INTEGER,date_status TEXT,primary_date TEXT,body TEXT)')
    connection.execute("CREATE VIRTUAL TABLE search USING fts5(body,tokenize='unicode61')")
    docs={d['document_id']:d for d in prepared['documents']}
    for row in prepared['pages']:
        review=docs[row['document_id']]['editorial']['date_review']
        cursor=connection.execute('INSERT INTO pages VALUES (?,?,?,?,?,?,?)',(row['id'],row['document_id'],row['dataset'],row['pdf_page'],review['status'],review.get('primary_date'),row['text']))
        connection.execute('INSERT INTO search(rowid,body) VALUES (?,?)',(cursor.lastrowid,row['text']))
    return connection

def search(connection,question,*,document_id=None,dataset=None,date_status=None,date_from=None,date_to=None,limit=5):
    if not isinstance(question,str) or len(question)>1000 or not isinstance(limit,int) or not 1<=limit<=20:
        raise ValueError('Invalid query or result limit.')
    words=list(dict.fromkeys(w for w in re.findall(r'[a-z0-9]+',question.lower()) if len(w)>1 and w not in STOP))
    if not words:return []
    terms=' OR '.join('"'+w+'"' for w in words)
    where=['search MATCH ?'];params=[terms]
    if document_id is not None:
        if not re.fullmatch(r'EFTA\d{8}',document_id):raise ValueError('Invalid document ID.')
        where.append('p.document_id=?');params.append(document_id)
    if dataset is not None:
        if type(dataset) is not int or not 1<=dataset<=12:raise ValueError('Invalid dataset.')
        where.append('p.dataset=?');params.append(dataset)
    if date_status is not None:
        if date_status not in ['dated','uncertain','undated','unreviewed']:raise ValueError('Invalid date status.')
        where.append('p.date_status=?');params.append(date_status)
    for bound,operator in [(date_from,'>='),(date_to,'<=')]:
        if bound is not None:
            if not isinstance(bound,str) or date.fromisoformat(bound).isoformat()!=bound:raise ValueError('Invalid ISO day.')
            where.append(f'p.primary_date {operator} ?');params.append(bound)
    if date_from and date_to and date_from>date_to:raise ValueError('Reversed dates.')
    params.append(limit)
    sql='SELECT p.id,p.document_id,p.pdf_page,bm25(search) AS rank FROM search JOIN pages p ON p.rowid=search.rowid WHERE '+' AND '.join(where)+' ORDER BY rank,p.document_id,p.pdf_page LIMIT ?'
    return [dict(row) for row in connection.execute(sql,params)]
