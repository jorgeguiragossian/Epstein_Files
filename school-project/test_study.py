"""Check evaluation invariants and feature isolation, rather than matching implementation details."""
import collections, csv, hashlib, io, json, unittest
from pathlib import Path
from features import CONFIGS, fit_space, feature_dict
ROOT=Path(__file__).resolve().parent

class StudyTests(unittest.TestCase):
    def test_heldout_vocabulary_isolation(self):
        space=fit_space(['bank statement balance', 'court order hearing'],CONFIGS['nb_combined'])
        before=json.dumps(space,sort_keys=True)
        features=feature_dict('unseenholdoutsentinel sender message',space)
        self.assertNotIn('unseenholdoutsentinel',space['unigrams'])
        self.assertFalse(any('unseenholdoutsentinel' in k for k in features))
        self.assertEqual(before,json.dumps(space,sort_keys=True))

    def test_partition_and_predictions(self):
        rows=list(csv.DictReader(io.StringIO((ROOT/'data/labeled-pages.csv').read_text(encoding='utf-8'))))
        by_id={r['file_id']:r for r in rows}
        folds=json.loads((ROOT/'results/folds.json').read_text())
        seen=[]
        for fold in folds:
            train,test=fold['train_ids'],fold['test_ids']
            self.assertEqual(set(train)|set(test),set(by_id))
            self.assertFalse({by_id[i]['group_id'] for i in train}&{by_id[i]['group_id'] for i in test})
            seen.extend(test)
        self.assertEqual(collections.Counter(seen),collections.Counter(by_id.keys()))
        preds=list(csv.DictReader(io.StringIO((ROOT/'results/predictions.csv').read_text(encoding='utf-8'))))
        metrics=json.loads((ROOT/'results/metrics.json').read_text())
        for name,m in metrics.items():
            p=[r for r in preds if r['model']==name]
            self.assertEqual(collections.Counter(r['file_id'] for r in p),collections.Counter(by_id.keys()))
            self.assertAlmostEqual(sum(r['actual']==r['predicted'] for r in p)/len(p),m['accuracy'])
            self.assertEqual(sum(sum(row) for row in m['confusion_matrix']),len(rows))
        self.assertTrue(all(hashlib.sha256(r['text'].encode()).hexdigest()==r['text_sha256'] for r in rows))

if __name__=='__main__':unittest.main()
