"""All chart values are calculated from the selected real CSV using Pandas."""
import json
import pandas as pd
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
from ..core.config import ART

def rank(values, limit=15):
    return [{'name':str(k),'value':int(v)} for k,v in values[values.ne('')].value_counts().head(limit).items()]

def summary(repo, crop=None, type=None, state=None):
    f = repo.filtered(crop,type,state)
    types = f.query_type[f.query_type.ne('')].value_counts()
    return {'total_queries':len(f),'crop_count':int(f.crop.nunique()),
            'type_count':len(types),'state_count':int(f.state[f.state.ne('')].nunique()),
            'top_type':str(types.index[0]) if len(types) else None,
            'avg_question_words':round(float(f.question_length.mean()),1) if len(f) else 0,
            'avg_answer_words':round(float(f.answer_length.mean()),1) if len(f) else 0}

def charts(repo,crop=None,type=None,state=None,source='labelled'):
    f = repo.filtered(crop,type,state)
    def histogram(col):
        edges = [0,5,10,15,20,30,50,100,float('inf')]
        labels = ['0–4','5–9','10–14','15–19','20–29','30–49','50–99','100+']
        counts = pd.cut(f[col],bins=edges,labels=labels,right=False).value_counts(sort=False)
        return [{'name':str(k),'value':int(v)} for k,v in counts.items()]
    words = f.loc[~f.question.str.startswith('[Historical'),'question'].str.lower().str.findall(r'[a-z]{3,}').explode().dropna()
    words = words[~words.isin(ENGLISH_STOP_WORDS)]
    group = f[f.query_type.ne('')].groupby(['crop','query_type']).size()
    stages = json.loads((ART/('kaggle_cleaning.json' if source=='kaggle' else 'cleaning.json')).read_text())['stages']
    avg = f.groupby('crop')[['question_length','answer_length']].mean().round(1)
    return {'crop':rank(f.crop),'type':rank(f.query_type),'state':rank(f.state),
            'question_length':histogram('question_length'),'answer_length':histogram('answer_length'),
            'words':rank(words),'heatmap':[{'crop':c,'type':t,'value':int(v)} for (c,t),v in group.items()],
            'avg_lengths':[{'name':c,'value':float(row.question_length),'answer':float(row.answer_length)} for c,row in avg.iterrows()],
            'cleaning':[{'name':s['stage'],'value':s['rows']} for s in stages]}
