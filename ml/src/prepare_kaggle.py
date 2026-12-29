"""Clean the actual Kaggle KCC question/answer CSV for the local dashboard.

Usage: python ml/src/prepare_kaggle.py --input ml/data/raw/kaggle.csv
The file has only questions and answers. Crop is derived from explicit mentions;
no query category, location, or disease diagnosis is invented.
"""
import argparse
import json
import numpy as np
import pandas as pd
from common import ART, DATA, RAW, question_key

CROP_PATTERNS = {'wheat': r'\bwheat\b', 'rice': r'\b(?:rice|paddy)\b', 'cotton': r'\bcotton\b'}
URL = 'https://www.kaggle.com/datasets/daskoushik/farmers-call-query-data-qa'

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', default=str(RAW/'kaggle.csv'))
    raw = pd.read_csv(parser.parse_args().input)
    if not {'questions', 'answers'}.issubset(raw.columns):
        raise ValueError('Expected the Kaggle columns questions and answers.')
    stages = [{'stage': 'Original rows', 'rows': len(raw)}]
    df = raw[['questions','answers']].dropna().copy()
    df = df.apply(lambda col: col.astype(str).str.strip())
    df = df[(df.questions != '') & (df.answers != '')].copy()
    stages.append({'stage': 'Nonempty Q&A', 'rows': len(df)})
    df['key'] = df.questions.map(question_key)
    df = df[df.key.str.len() >= 10].drop_duplicates('key').copy()
    stages.append({'stage':'Distinct questions', 'rows':len(df)})
    crop_matches = pd.DataFrame({crop: df.questions.str.contains(pat, case=False, regex=True)
                                 for crop, pat in CROP_PATTERNS.items()})
    # Keep only one explicit supported crop, instead of guessing from the answer.
    df = df.loc[crop_matches.sum(axis=1).eq(1)].copy()
    df['crop'] = crop_matches.loc[df.index].idxmax(axis=1)
    stages.append({'stage':'One supported crop', 'rows':len(df)})
    df['question_length'] = df.questions.str.split().str.len()
    df['answer_length'] = df.answers.str.split().str.len()
    # Historical questions/answers may contain personal details and unverified chemical advice.
    # Ship no original Kaggle text. The derived numeric data is sufficient for EDA.
    df = df.reset_index(drop=True)
    out = pd.DataFrame({
        'id': np.arange(1, len(df)+1),
        'crop': df.crop,
        'query_type': '', 'question': '[Historical text withheld]',
        'answer': '[Historical answer withheld]', 'state': '',
        'question_length': df.question_length, 'answer_length': df.answer_length,
        'chemical_mentions': '', 'source': 'Kaggle KCC (derived)'
    })
    out.to_csv(DATA/'kaggle_queries.csv', index=False)
    meta = {'name':'Farmers Call Query (KCC) Data', 'url': URL,
            'raw_rows': len(raw), 'columns': list(raw.columns),
            'missing': {str(k):int(v) for k,v in raw.isna().sum().items()},
            'stages': stages, 'clean_rows':len(out),
            'crop_counts':{str(k):int(v) for k,v in out.crop.value_counts().items()},
            'note':'One explicitly named supported crop; no original text, type labels or locations are exported. Historical Indian data, not a representative Pakistani sample.'}
    (ART/'kaggle_cleaning.json').write_text(json.dumps(meta,indent=2), encoding='utf-8')
    print(json.dumps(meta, indent=2))

if __name__ == '__main__':
    main()
