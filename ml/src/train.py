"""Train split only; validation chooses abstention threshold; test untouched until final evaluation."""
import json, datetime
import pandas as pd, numpy as np, sklearn, joblib
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.dummy import DummyClassifier
from sklearn.metrics import accuracy_score, f1_score, classification_report, confusion_matrix
from common import *
def main():
    df=pd.read_csv(PROCESSED/'queries.csv').fillna('')
    train,rest=train_test_split(df,test_size=.30,random_state=42,stratify=df.query_type)
    val,test=train_test_split(rest,test_size=.50,random_state=42,stratify=rest.query_type)
    x=lambda d: ('crop_'+d.crop+' '+d.question).tolist()
    y=lambda d:d.query_type
    model=Pipeline([('tfidf',TfidfVectorizer(ngram_range=(1,2),min_df=2,max_features=28000,sublinear_tf=True,strip_accents='unicode')),('classifier',LogisticRegression(max_iter=400,class_weight=None,C=5,random_state=42))])
    model.fit(x(train),y(train))
    baseline=DummyClassifier(strategy='most_frequent').fit(x(train),y(train))
    vprob=model.predict_proba(x(val)); vpred=model.classes_[vprob.argmax(1)]; vmax=vprob.max(1)
    choices=[]
    for t in np.arange(.35,.91,.05):
        mask=vmax>=t; coverage=float(mask.mean())
        if mask.any(): choices.append((round(float(t),2),coverage,float((vpred[mask]==y(val).to_numpy()[mask]).mean())))
    feasible=[c for c in choices if c[1]>=.15 and c[2]>=.75]
    selected=max(feasible,key=lambda c:c[1]) if feasible else max(choices,key=lambda c:c[1]*c[2])
    pred=model.predict(x(test)); base=baseline.predict(x(test)); labels=model.classes_.tolist()
    meta={'trained_on':datetime.date.today().isoformat(),'dataset':'KCC Cleaned English Dataset','dataset_revision':'738ca6fc07497fb40fc9299823cce59c3e0db426','sklearn_version':sklearn.__version__,'split_sizes':{'train':len(train),'validation':len(val),'test':len(test)},'labels':labels,'accuracy':accuracy_score(y(test),pred),'macro_f1':f1_score(y(test),pred,average='macro'),'baseline_accuracy':accuracy_score(y(test),base),'baseline_macro_f1':f1_score(y(test),base,average='macro'),'classification_report':classification_report(y(test),pred,output_dict=True,zero_division=0),'confusion_matrix':confusion_matrix(y(test),pred,labels=labels).tolist(),'min_confidence':selected[0],'validation_coverage':selected[1],'validation_selective_accuracy':selected[2],'validation_threshold_grid':choices,'note':'Evaluation on held-out unique normalized questions from the sampled historical Indian dataset, not on Pakistani farms.'}
    joblib.dump(model,ART/'model.joblib',compress=3)
    (ART/'model_meta.json').write_text(json.dumps(meta,indent=2))
    for name,d in [('train',train),('validation',val),('test',test)]: d.to_csv(PROCESSED/f'{name}.csv',index=False)
    print(json.dumps({k:meta[k] for k in ['split_sizes','accuracy','macro_f1','baseline_macro_f1','min_confidence']},indent=2))
if __name__=='__main__': main()
