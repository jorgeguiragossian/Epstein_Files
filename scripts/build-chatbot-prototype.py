"""Build a self-contained dashboard Worker from pinned published text; no network/secrets."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def main():
    source_path=ROOT/'chatbot/source.json'
    source=json.loads(source_path.read_text(encoding='utf-8'))
    bundle=ROOT/'site-dist/data/pilot.json'
    if hashlib.sha256(bundle.read_bytes()).hexdigest()!=source['published_bundle_sha256']:
        raise ValueError('Published baseline changed; explicitly review source provenance before rebuilding.')
    document=json.loads(bundle.read_text(encoding='utf-8'))['documents'][source['id']]
    assert document['sha256']==source['sha256']
    assert len(source['pages'])==document['page_count']
    for page,published in zip(source['pages'],document['pages']):
        assert page['number']==published['number'] and page['text']==published['text']
        assert hashlib.sha256(page['text'].encode()).hexdigest()==page['text_sha256']
    worker=(ROOT/'chatbot/worker.mjs').read_text(encoding='utf-8')
    imported="import SOURCE from './source.json' with {type:'json'};"
    assert worker.count(imported)==1
    worker=worker.replace(imported,'const SOURCE = '+json.dumps(source,ensure_ascii=False)+';',1)
    trial=json.loads((ROOT/'chatbot/trial-package.json').read_text(encoding='utf-8'))
    assert trial['published_bundle_sha256']==source['published_bundle_sha256']
    module=(ROOT/'chatbot/search-trial.mjs').read_text(encoding='utf-8')
    dependency="import TRIAL from './trial-package.json' with {type:'json'};"
    link="import {handleSearchTrial} from './search-trial.mjs';"
    assert module.count(dependency)==1 and worker.count(link)==1
    module=module.replace(dependency,'const TRIAL = '+json.dumps(trial,ensure_ascii=False)+';',1)
    worker=module+'\n'+worker.replace(link,'',1)
    folder=ROOT/'tmp/chatbot-prototype';folder.mkdir(parents=True,exist_ok=True)
    target=folder/'worker-dashboard.mjs';target.write_text(worker,encoding='utf-8')
    info=dict(source_document=source['id'],source_sha256=source['sha256'],pages=len(source['pages']),
        artifact=target.relative_to(ROOT).as_posix(),bytes=target.stat().st_size,
        artifact_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
        scope='Offline build only; no model calls, secrets or deployment.')
    (folder/'build-info.json').write_text(json.dumps(info,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(info,indent=2))

if __name__=='__main__':main()
