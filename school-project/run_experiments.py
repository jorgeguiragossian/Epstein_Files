"""Reproduce grouped out-of-fold NLTK experiments. No network or private corpus needed."""
import argparse, collections, csv, hashlib, importlib.metadata, json, platform
from pathlib import Path
import numpy as np
from nltk import NaiveBayesClassifier
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.svm import LinearSVC
from features import CONFIGS, fit_space, feature_dict

ROOT=Path(__file__).resolve().parent
CLASSES=['correspondence','financial','legal']
SEED=1729

def write_json(path, value):
    path.write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')

def score(y, pred):
    report=classification_report(y,pred,labels=CLASSES,output_dict=True,zero_division=0)
    return dict(accuracy=sum(a==b for a,b in zip(y,pred))/len(y),
                macro_f1=report['macro avg']['f1-score'],weighted_f1=report['weighted avg']['f1-score'],
                per_class={c:report[c] for c in CLASSES},
                confusion_matrix=confusion_matrix(y,pred,labels=CLASSES).tolist())

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=ROOT/'results');args=ap.parse_args()
    out=args.output;out.mkdir(parents=True,exist_ok=True);(out/'vocabularies').mkdir(exist_ok=True)
    source=ROOT/'data/labeled-pages.csv';rows=list(csv.DictReader(source.open(encoding='utf-8')))
    ids=[r['file_id'] for r in rows];texts=[r['text'] for r in rows];y=[r['label'] for r in rows];groups=[r['group_id'] for r in rows]
    assert len(set(ids))==len(ids) and set(y)==set(CLASSES)
    assert all(hashlib.sha256(r['text'].encode()).hexdigest()==r['text_sha256'] for r in rows)
    splitter=StratifiedGroupKFold(n_splits=3,shuffle=True,random_state=SEED)
    splits=list(splitter.split(texts,y,groups));folds=[]
    for k,(train,test) in enumerate(splits):
        assert not set(groups[i] for i in train)&set(groups[i] for i in test)
        assert set(y[i] for i in train)==set(CLASSES), 'Every training fold must contain all classes.'
        folds.append(dict(fold=k+1,train_ids=[ids[i] for i in train],test_ids=[ids[i] for i in test],
                          train_counts=dict(collections.Counter(y[i] for i in train)),test_counts=dict(collections.Counter(y[i] for i in test))))
    # Freeze memberships before fitting or predicting any model.
    write_json(out/'folds.json',folds)
    predictions=[];results={}
    for name,config in [('majority_baseline',None),*CONFIGS.items()]:
        oof=[None]*len(rows);fold_results=[];feature_counts=[]
        for k,(train,test) in enumerate(splits):
            if config is None:
                counts=collections.Counter(y[i] for i in train)
                majority=sorted(CLASSES,key=lambda c:(-counts[c],c))[0]
                preds=[majority]*len(test);feature_counts.append(0)
            else:
                space=fit_space([texts[i] for i in train],config)
                write_json(out/'vocabularies'/f'{name}-fold-{k+1}.json',space)
                train_features=[feature_dict(texts[i],space) for i in train]
                test_features=[feature_dict(texts[i],space) for i in test]
                keys=sorted(train_features[0]);feature_counts.append(len(keys))
                if config['algorithm']=='nb':
                    model=NaiveBayesClassifier.train(list(zip(train_features,[y[i] for i in train])))
                    preds=model.classify_many(test_features)
                else:
                    # Explicit feature order -> Boolean numeric matrix. No text vectorizer.
                    a=np.array([[int(d[key]) for key in keys] for d in train_features],dtype=float)
                    b=np.array([[int(d[key]) for key in keys] for d in test_features],dtype=float)
                    model=LinearSVC(C=1.0,random_state=SEED,max_iter=20000)
                    model.fit(a,[y[i] for i in train]);preds=model.predict(b).tolist()
            fold_results.append(score([y[i] for i in test],preds))
            for i,pred in zip(test,preds):
                assert oof[i] is None;oof[i]=pred
                predictions.append(dict(model=name,fold=k+1,file_id=ids[i],group_id=groups[i],actual=y[i],predicted=pred))
        assert all(p is not None for p in oof)
        result=score(y,oof);result.update(folds=fold_results,feature_counts=feature_counts,
            fold_macro_f1_mean=float(np.mean([f['macro_f1'] for f in fold_results])),
            fold_macro_f1_std=float(np.std([f['macro_f1'] for f in fold_results],ddof=1)))
        results[name]=result
        print(f"{name}: OOF macro-F1={result['macro_f1']:.3f}, accuracy={result['accuracy']:.3f}")
    write_json(out/'metrics.json',results)
    with (out/'predictions.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(predictions[0]));w.writeheader();w.writerows(predictions)
    with (out/'comparison.csv').open('w',newline='',encoding='utf-8') as f:
        fields=['model','accuracy','macro_f1','weighted_f1','fold_macro_f1_mean','fold_macro_f1_std']
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        w.writerows(dict(model=n,**{k:r[k] for k in fields[1:]}) for n,r in results.items())
    versions={p:importlib.metadata.version(p) for p in ['nltk','scikit-learn','numpy','scipy','matplotlib']}
    write_json(out/'provenance.json',dict(seed=SEED,python=platform.python_version(),versions=versions,
        input_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),classes=CLASSES,samples=len(rows),
        class_counts=dict(collections.Counter(y)),groups=len(set(groups)),
        groups_per_class={c:len({g for g,t in zip(groups,y) if t==c}) for c in CLASSES},
        splitter='StratifiedGroupKFold(n_splits=3, shuffle=True, random_state=1729)',
        configs=CONFIGS,selection='Predeclared feature configurations; no independent final test set. Exploratory comparison.'))

if __name__=='__main__': main()
