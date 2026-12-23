"""Prepare reproducible page-aware cohort and full-pilot exports offline."""
import json
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from chatbot.collection import COHORT,export,load_published,prepare

def main():
    bundle,sha=load_published()
    summaries={}
    for scope,ids in [('cohort',COHORT),('pilot',None)]:
        summaries[scope]=export(prepare(bundle,ids),ROOT/'tmp/chatbot-collection'/scope,sha,scope)
    target=ROOT/'chatbot/collection-export-summary.json'
    target.write_text(json.dumps(summaries,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(summaries,indent=2,ensure_ascii=False))

if __name__=='__main__':main()
