import copy
import json
import tempfile
import unittest
from pathlib import Path
from chatbot.collection import ROOT,COHORT,build_lexical_index,digest,export,load_published,prepare,search

class CollectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle,cls.sha=load_published();cls.cohort=prepare(cls.bundle,COHORT)

    def test_full_export_preserves_text_hashes_and_all_page_mappings(self):
        result=prepare(self.bundle)
        self.assertEqual((len(result['documents']),len(result['coverage']),len(result['pages'])),(265,3434,2817))
        self.assertEqual(len({p['id'] for p in result['coverage']}),3434)
        for row in result['pages']:
            source=self.bundle['documents'][row['document_id']]['pages'][row['pdf_page']-1]
            self.assertEqual(row['text'],source['text'])
            self.assertEqual(row['native_text_sha256'],digest(source['text'].encode()))
            self.assertNotIn('editorial',row)

    def test_sparse_image_metadata_and_uncertain_financial_text_are_retained(self):
        docs={d['document_id']:d for d in self.cohort['documents']}
        self.assertEqual(docs['EFTA00000017']['exported_pages'],0)
        self.assertEqual(docs['EFTA00000017']['screened_out_pages'],1)
        bank=docs['EFTA01280951']
        self.assertEqual(bank['editorial']['date_review']['status'],'uncertain')
        self.assertEqual(bank['exported_pages'],2)
        period=bank['editorial']['source_quality_review']['date_observations'][0]
        self.assertEqual(period['page_scope'],{'pdf_page_start':1,'pdf_page_end':2})
        self.assertEqual(period['period_start'],'2015-11-01')

    def test_exports_are_reproducible_and_roundtrip_native_newlines(self):
        folder=ROOT/'tmp';folder.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=folder) as temporary:
            a=Path(temporary)/'a';b=Path(temporary)/'b'
            ma=export(self.cohort,a,self.sha,'cohort');mb=export(self.cohort,b,self.sha,'cohort')
            self.assertEqual(ma,mb)
            for name,info in ma['files'].items():
                self.assertEqual((a/name).read_bytes(),(b/name).read_bytes())
                self.assertEqual(digest((a/name).read_bytes()),info['sha256'])
            rows=[json.loads(line) for line in (a/'native-pages.jsonl').read_text(encoding='utf-8').splitlines()]
            self.assertTrue(any('\n' in r['text'] for r in rows))
            self.assertEqual(len(rows),21)

    def test_export_rejects_nonworkspace_destination_and_changed_source_pin(self):
        with self.assertRaises(ValueError):export(self.cohort,ROOT/'chatbot/not-an-export',self.sha,'cohort')
        with self.assertRaises(ValueError):load_published(ROOT/'chatbot/source.json')

    def test_source_mapping_corruption_fails_before_export(self):
        changed=copy.deepcopy(self.bundle)
        changed['documents']['EFTA00064578']['pages'][0]['number']=999
        with self.assertRaises(ValueError):prepare(changed,COHORT)
        with self.assertRaises(ValueError):prepare(self.bundle,['EFTA99999999'])

    def test_filters_scope_before_ranking_and_do_not_promote_period_to_day(self):
        conn=build_lexical_index(self.cohort)
        try:
            bank=search(conn,'FIFTH THIRD BANK',date_status='uncertain')
            self.assertTrue(bank)
            self.assertTrue(all(r['document_id']=='EFTA01280951' for r in bank))
            self.assertEqual(search(conn,'FIFTH THIRD BANK',date_from='2015-11-01',date_to='2015-11-30'),[])
            self.assertEqual(search(conn,'camera',document_id='EFTA00000017'),[])
            legal=search(conn,'Discovery privacy order',dataset=7)
            self.assertTrue(legal)
            self.assertTrue(all(r['document_id']=='EFTA00009658' for r in legal))
            self.assertEqual(search(conn,'" OR * ; DROP TABLE pages; --',document_id='EFTA00000017'),[])
            self.assertGreater(conn.execute('SELECT COUNT(*) FROM pages').fetchone()[0],0)
            for bad in [{'dataset':99},{'document_id':'../source'},{'date_from':'2020-02-30'},{'date_from':'2022-01-01','date_to':'2021-01-01'},{'limit':100}]:
                with self.assertRaises(ValueError):search(conn,'camera',**bad)
        finally:conn.close()

if __name__=='__main__':unittest.main()
