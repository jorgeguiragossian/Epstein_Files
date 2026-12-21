"""Freeze classification-readiness metadata; suggestions are never ground-truth labels."""
import argparse,collections,csv,hashlib,json,re,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def tokens(text):return re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?",text.lower())
def clean(text):
    lines=[]
    for line in text.splitlines():
        if re.search(r'EFTA\d|SDNY[_ -]|DB-SDNY|GM_GLSDNY|CONFIDENTIAL|PURSUANT TO FED|^\s*Page\s+\d|https?://|file://',line,re.I):continue
        lines.append(line)
    return '\n'.join(lines)
def candidate(text):
    t=text.lower();head=t[:6000]
    counts={
      'correspondence':sum(bool(re.search(p,head,re.M)) for p in [r'^\s*from\s*:',r'^\s*to\s*:',r'^\s*sent\s*:',r'^\s*subject\s*:',r'^\s*dear\b']),
      'legal':sum(bool(re.search(p,head)) for p in [r'united states district court',r'grand jury presentation',r'search and seizure warrant',r'protective order',r'court of appeals',r'code of federal regulations',r'grand jury,',r'\b(?:indictment|deposition|transcript)\b']),
      'financial':sum(bool(re.search(p,head)) for p in [r'statement period',r'portfolio (?:at a glance|holdings)',r'account application',r'summary of account',r'wealth management',r'pwm bis',r'\b(?:deutsche bank|jpmorgan|j\.p\. morgan)\b'])}
    if counts['correspondence']>=2:return 'correspondence',counts
    if counts['financial']>=1:return 'financial',counts
    if counts['legal']>=1:return 'legal',counts
    return 'manual_screen',counts
def main(bundle):
    dest=ROOT/'data';dest.mkdir(exist_ok=True);private=ROOT/'private';private.mkdir(exist_ok=True)
    assert not (dest/'readiness.json').exists(),'Frozen audit exists'
    b=json.loads(bundle.read_text(encoding='utf-8'));shutil.copyfile(bundle,private/'pilot-snapshot.json')
    docs=sorted(b['documents'].values(),key=lambda d:(d['dataset'],d['id']));rows=[];shingles={};normalized={}
    for d in docs:
        raw=d['pages'][0]['text'];text=clean(raw);words=tokens(text);label,scores=candidate(raw)
        usable='text_adequate' if len(words)>=60 else ('text_limited' if len(words)>=20 else 'image_or_sparse')
        norm=' '.join(words);normalized[d['id']]=hashlib.sha256(norm.encode()).hexdigest() if len(words)>=20 else None
        shingles[d['id']]={tuple(words[i:i+5]) for i in range(max(0,len(words)-4))}
        rows.append(dict(file_id=d['id'],dataset=d['dataset'],pdf_pages=d['page_count'],input_pdf_page=1,opening_page_words=len(words),text_readiness=usable,candidate_label=label,suggestion_scores=json.dumps(scores,sort_keys=True),source_sha256=d['sha256'],opening_page_sha256=hashlib.sha256(raw.encode()).hexdigest(),normalized_text_sha256=normalized[d['id']] or '',source_url=d['url']))
    pairs=[]
    for i,a in enumerate(docs):
        for bb in docs[i+1:]:
            x,y=a['id'],bb['id'];s,t=shingles[x],shingles[y]
            if a['sha256']==bb['sha256']:kind='exact_pdf'
            elif normalized[x] and normalized[x]==normalized[y]:kind='exact_opening_text'
            elif min(len(s),len(t))>=35:
                common=len(s&t);jac=common/len(s|t);contain=common/min(len(s),len(t))
                if jac>=.65 and common>=35:kind='high_opening_overlap'
                elif contain>=.85 and common>=60:kind='opening_containment'
                else:continue
            else:continue
            common=len(s&t);pairs.append(dict(file_a=x,file_b=y,kind=kind,jaccard=round(common/len(s|t),4) if s|t else 0,containment=round(common/min(len(s),len(t)),4) if s and t else 0,group_review='required_before_evaluation'))
    for name,records in [('corpus-inventory.csv',rows),('duplicate-candidates.csv',pairs)]:
        with (dest/name).open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=list(records[0]) if records else ['file_a','file_b','kind']);w.writeheader();w.writerows(records)
    audit=dict(source_bundle_sha256=hashlib.sha256(bundle.read_bytes()).hexdigest(),source_build=json.loads((bundle.parent.parent/'build-info.json').read_text()),documents=len(docs),pdf_pages=sum(d['page_count'] for d in docs),classification_input='Opening PDF page only;one example per source PDF;page1classification,not full packet classification',readiness_counts=dict(collections.Counter(r['text_readiness'] for r in rows)),candidate_counts=dict(collections.Counter(r['candidate_label'] for r in rows if r['text_readiness']=='text_adequate')),overlap_pairs=len(pairs),overlap_kinds=dict(collections.Counter(r['kind'] for r in pairs)),ground_truth_labels_created=0,warning='Rules are annotation-routing suggestions,not gold labels or evaluated classifier results. Non-random pilot;class and quality coverage limits must be reported.')
    (dest/'readiness.json').write_text(json.dumps(audit,indent=2)+'\n',encoding='utf-8');print(json.dumps(audit,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,default=ROOT.parent/'site-dist/data/pilot.json');main(p.parse_args().bundle)
