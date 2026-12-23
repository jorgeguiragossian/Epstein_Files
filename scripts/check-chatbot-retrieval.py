"""Measure declared cohort queries on an offline keyword baseline, not an AI model."""
import json
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from chatbot.collection import COHORT,build_lexical_index,load_published,prepare,search

def main():
    bundle,sha=load_published();prepared=prepare(bundle,COHORT)
    cases=json.loads((ROOT/'chatbot/retrieval-cases.json').read_text(encoding='utf-8'))['cases']
    records=[];connection=build_lexical_index(prepared)
    try:
        for case in cases:
            hits=search(connection,case['query'],limit=case['k'],**case['filters'])
            pairs={(h['document_id'],h['pdf_page']) for h in hits}
            expected={(p['document_id'],p['pdf_page']) for p in case['expected_pages']}
            if case['kind']=='positive_retrieval':passed=expected<=pairs
            elif case['kind']=='multi_document_retrieval':passed=set(case['expected_documents'])<={h['document_id'] for h in hits}
            elif case['kind']=='metadata_only':
                doc=next(d for d in prepared['documents'] if d['document_id']==case['expected_catalog_document'])
                passed=not hits and doc['exported_pages']==0 and doc['pdf_pages']==1
            else:passed=None
            records.append({'id':case['id'],'kind':case['kind'],'passed':passed,'hits':hits})
    finally:connection.close()
    graded=[r for r in records if r['passed'] is not None]
    result={'schema_version':1,'published_bundle_sha256':sha,'scope':'In-memory SQLite FTS5/BM25 lexical smoke test on five documents. No embedding index/provider upload/model evaluation. No tuning after scores; failed cases retained.',
        'cohort_documents':len(prepared['documents']),'indexed_native_pages':len(prepared['pages']),
        'graded_cases':len(graded),'passed':sum(r['passed'] for r in graded),'ungraded_answer_case_count':len(records)-len(graded),'results':records}
    (ROOT/'chatbot/retrieval-baseline-results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='results'},indent=2))
    for r in graded:
        if not r['passed']:print('Expected evidence missing from top results:',r['id'])

if __name__=='__main__':main()
