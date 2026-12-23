import TRIAL from './trial-package.json' with {type:'json'};

const trialPages=new Map(TRIAL.pages.map(p=>[p.filename,p]));
const trialNormalize=text=>text.replace(/\s+/gu,' ').trim();
function trialJSON(value,status=200){return Response.json(value,{status,headers:{'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer'}});}
class TrialError extends Error{constructor(code){super(code);this.code=code;}}
async function trialAPI(fetchImpl,key,path,method='GET',body){
  let response;
  try{response=await fetchImpl('https://api.openai.com/v1'+path,{method,headers:{Authorization:'Bearer '+key,'Content-Type':'application/json'},...(body?{body:JSON.stringify(body)}:{}),signal:AbortSignal.timeout(30000)});}
  catch{throw new TrialError('SEARCH_CONNECTION_FAILED');}
  if(!response.ok)throw new TrialError(response.status===429?'SEARCH_USAGE_LIMIT':response.status===401||response.status===403?'SEARCH_ACCESS_DENIED':'SEARCH_PROVIDER_ERROR');
  try{return await response.json();}catch{throw new TrialError('SEARCH_RESPONSE_INVALID');}
}
export function mapTrialResults(data){
  if(!data||!Array.isArray(data.data))throw new TrialError('SEARCH_RESPONSE_INVALID');
  const matches=[],seen=new Set();let rejected=0;
  for(const row of data.data){
    const page=trialPages.get(row.filename);
    if(!page||!Array.isArray(row.content)){rejected++;continue;}
    for(const chunk of row.content){
      if(chunk.type!=='text'||typeof chunk.text!=='string'){rejected++;continue;}
      const quote=trialNormalize(chunk.text);
      if(quote.length<10||!trialNormalize(page.text).includes(quote)){rejected++;continue;}
      const id=page.id+':offset'+trialNormalize(page.text).indexOf(quote)+':length'+quote.length;
      if(seen.has(id))continue;seen.add(id);
      matches.push({id,document_id:page.document_id,pdf_page:page.pdf_page,quote,
        url:page.viewer_url,source_url:page.source_url,text_tier:page.text_tier,
        native_text_sha256:page.native_text_sha256,
        relevance_score:typeof row.score==='number'&&Number.isFinite(row.score)?row.score:null});
    }
  }
  return {matches:matches.slice(0,10),rejected_chunks:rejected,
    notice:'Retrieval candidates only. Matching text does not prove it answers the question. Top results are not an exhaustive collection search.'};
}
export async function handleSearchTrial(request,env,{fetchImpl,authenticate,readJSON}){
  const url=new URL(request.url);
  if(request.method==='GET'&&url.pathname==='/trial')return trialHTML();
  if(!['/api/trial/status','/api/trial/search'].includes(url.pathname))return trialJSON({error:'Not found.'},404);
  if(request.method!=='POST')return trialJSON({error:'Use POST.'},405);
  const blocked=await authenticate(request,env);if(blocked)return blocked;
  if(!/^application\/json(?:\s*;|$)/i.test(request.headers.get('Content-Type')||''))return trialJSON({error:'Send JSON.'},415);
  let body;try{body=await readJSON(request);}catch{return trialJSON({error:'Invalid or oversized JSON.'},400);}
  if(!body||Array.isArray(body)||typeof body!=='object')return trialJSON({error:'Send a JSON object.'},400);
  const store=env.CHAT_VECTOR_STORE_ID;
  if(typeof store!=='string'||!/^vs_[A-Za-z0-9_-]{6,100}$/.test(store))return trialJSON({error:'Set CHAT_VECTOR_STORE_ID to the dedicated trial store ID in Worker settings.'},503);
  const search=url.pathname.endsWith('/search');
  if(search?(Object.keys(body).some(k=>k!=='question')||typeof body.question!=='string'||!body.question.trim()||body.question.length>1000):Object.keys(body).length>0)return trialJSON({error:'Invalid trial request.'},400);
  try{
    const metadata=await trialAPI(fetchImpl,env.OPENAI_API_KEY,'/vector_stores/'+store);
    if(metadata.status!=='completed'||metadata.file_counts?.total!==TRIAL.pages.length||metadata.file_counts?.completed!==TRIAL.pages.length)return trialJSON({error:'The trial store must contain exactly21completed page files. Check the upload/indexing status.'},409);
    if(search){
      const found=await trialAPI(fetchImpl,env.OPENAI_API_KEY,'/vector_stores/'+store+'/search','POST',{query:body.question.trim(),max_num_results:10});
      return trialJSON({...mapTrialResults(found),scope:TRIAL.scope,full_store_mapping_rechecked:false,
        coverage_note:'This search verifies returned excerpts against pinned local pages. Use the separate mapping check to audit every filename and byte count. No generated answer or text-generation model request.'});
    }
    const listed=await trialAPI(fetchImpl,env.OPENAI_API_KEY,'/vector_stores/'+store+'/files?limit=100');
    if(!Array.isArray(listed.data)||listed.has_more||listed.data.length!==TRIAL.pages.length)throw new TrialError('SEARCH_STORE_CONTENTS_MISMATCH');
    const files=[];
    for(let i=0;i<listed.data.length;i+=4){
      const batch=await Promise.all(listed.data.slice(i,i+4).map(async file=>{
        if(typeof file.id!=='string'||!/^file[-_][A-Za-z0-9_-]{1,100}$/.test(file.id))throw new TrialError('SEARCH_FILE_ID_INVALID');
        const details=await trialAPI(fetchImpl,env.OPENAI_API_KEY,'/files/'+file.id);
        const local=trialPages.get(details.filename);
        return {file_id:file.id,filename:local?.filename||null,status:file.status,
          mapping_valid:Boolean(local&&details.bytes===local.bytes&&file.status==='completed')};
      }));files.push(...batch);
    }
    const ready=files.every(f=>f.mapping_valid)&&new Set(files.map(f=>f.filename)).size===TRIAL.pages.length;
    return trialJSON({mapping_ready:ready,expected_files:TRIAL.pages.length,files,
      indexed_usage_bytes:typeof metadata.usage_bytes==='number'?metadata.usage_bytes:null,
      expires_after:metadata.expires_after||null,expires_at:metadata.expires_at||null,
      notice:'Filename,byte-count and completed-status audit only. This does not hash all stored contents. Returned search excerpts are checked against local page text separately. No model answer generated.'},ready?200:409);
  }catch(problem){const code=problem instanceof TrialError?problem.code:'SEARCH_RESPONSE_INVALID';return trialJSON({error:'Hosted trial could not complete ('+code+'). No automatic retry was made.',diagnostic_code:code},502);}
}
function trialHTML(){
  const nonce=crypto.randomUUID();
  return new Response(`<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Five-document search trial</title>
<style nonce="${nonce}">body{font:17px/1.6 system-ui;max-width:850px;margin:40px auto;padding:0 20px;color:#21333e}label{display:block;margin-top:20px}input,textarea,button{font:inherit;padding:10px;box-sizing:border-box}input,textarea{width:100%}button{margin:12px 8px 12px 0}article{border:1px solid #ddd;padding:16px;margin:15px 0}blockquote{margin:10px 0;border-left:3px solid #789;padding-left:12px}small{color:#52616a}</style>
<h1>Search the five-document trial</h1><p>Retrieval testing only:21native text pages from4PDFs,plus metadata for1image-only PDF. Three sparse pages are excluded. This is not all265PDFs and does not generate AI answers.</p><p><a href="/">Return to Ask this document</a></p>
<label for="password">Prototype test password</label><input id="password" type="password" autocomplete="off" maxlength="128"><small>Use CHAT_TEST_TOKEN, never your OpenAI API key. The password stays in page memory.</small><p><button id="check">Check index mapping</button></p><p id="status" role="status" aria-live="polite">Checking the mapping reads provider metadata; search uses the hosted retrieval API. No text-generation model is called.</p>
<form id="search"><label for="question">Search question</label><textarea id="question" maxlength="1000" rows="3" required placeholder="Which pages discuss camera delivery tracking?"></textarea><button id="go" disabled>Search trial</button></form><section id="results"></section>
<script nonce="${nonce}">
const status=document.querySelector('#status'),results=document.querySelector('#results'),check=document.querySelector('#check'),go=document.querySelector('#go');function node(tag,text){const n=document.createElement(tag);n.textContent=text;return n;}
async function api(path,body){const r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+document.querySelector('#password').value},body:JSON.stringify(body)});const d=await r.json();if(!r.ok)throw new Error(d.error||'Mapping check failed. Confirm the21filenames and byte counts.');return d;}
check.onclick=async()=>{check.disabled=true;go.disabled=true;results.replaceChildren();status.textContent='Checking the trial index…';try{const d=await api('/api/trial/status',{});go.disabled=!d.mapping_ready;status.textContent=d.mapping_ready?'All21file mappings match. Search is ready.':'Mapping is incomplete.';results.append(node('p',d.notice));}catch(e){status.textContent=e.message;}finally{check.disabled=false;}};
document.querySelector('#search').onsubmit=async event=>{event.preventDefault();go.disabled=true;results.replaceChildren();status.textContent='Searching…';try{const d=await api('/api/trial/search',{question:document.querySelector('#question').value});status.textContent=d.matches.length+' matching excerpts; '+d.rejected_chunks+' unverified chunks omitted.';for(const hit of d.matches){const card=node('article','');const a=node('a',hit.document_id+' · PDF page '+hit.pdf_page);a.href=hit.url;a.target='_blank';a.rel='noopener noreferrer';card.append(a,node('blockquote',hit.quote));results.append(card);}results.append(node('p',d.notice),node('small',d.coverage_note));}catch(e){status.textContent=e.message;}finally{go.disabled=false;}};
</script></html>`,{headers:{'Content-Type':'text/html; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','Content-Security-Policy':`default-src 'none'; script-src 'nonce-${nonce}'; style-src 'nonce-${nonce}'; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'`}});
}
