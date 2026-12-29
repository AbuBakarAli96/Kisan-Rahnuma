"""Inspect, filter and clean KCC. Real labels only: fail if schema is missing."""
import argparse, json
import pandas as pd
from common import *
def clean(df, limit=30000, min_class=80):
    log=[]
    def record(stage,d): log.append({'stage':stage,'rows':len(d)}); print(stage,len(d))
    required={'Crop','QueryType','QueryText','KccAns','StateName'}
    if not required.issubset(df.columns): raise ValueError(f'Missing labels or fields: {required-set(df.columns)}')
    df=df[list(required)].rename(columns={'Crop':'crop','QueryType':'query_type','QueryText':'question','KccAns':'answer','StateName':'state'}).copy()
    record('Raw source',df)
    df=df.dropna(subset=['crop','query_type','question','answer']).copy()
    for col in ['crop','query_type','question','answer','state']: df[col]=df[col].fillna('Unknown').astype(str).str.strip()
    df=df[(df.question!='')&(df.answer!='')&(df.query_type!='')].copy(); record('Non-empty text',df)
    df['crop']=df.crop.str.lower().replace({'paddy':'rice','paddy (dhan)':'rice','rice (paddy)':'rice','cotton (kapas)':'cotton','kapas':'cotton'})
    df=df[df.crop.isin(CROPS)].copy(); record('Three crops',df)
    df['query_type']=df.query_type.str.replace(r'\s+',' ',regex=True).str.strip().str.title()
    before=df.query_type.value_counts().to_dict()
    # Numeric code 187 is ambiguous; remove rather than invent a label.
    mapping={'Plant Protection':'Plant Protection','Nutrient Management':'Nutrient Management','Fertilizer Use And Availability':'Nutrient Management','Weed Management':'Weed Management','Seeds':'Seeds & Varieties','Varieties':'Seeds & Varieties','Cultural Practices':'Cultural Practices','Field Preparation':'Cultural Practices','Water Management':'Water Management'}
    df=df[df.query_type.isin(mapping)].copy()
    df['query_type']=df.query_type.map(mapping)
    grouped_before=df.query_type.value_counts().to_dict()
    record('Supported agronomic labels',df)
    df['question']=df.question.map(redact)
    df['key']=df.question.map(question_key)
    df=df[df.key.str.len()>=10].drop_duplicates('key').copy(); record('Relevant and unique questions',df)
    counts=df.query_type.value_counts()
    df=df[df.query_type.isin(counts[counts>=min_class].index)].copy(); record('Rare labels removed',df)
    if len(df)>limit: df=df.sample(limit,random_state=42)
    counts=df.query_type.value_counts()
    df=df[df.query_type.isin(counts[counts>=20].index)].copy()
    record('Reproducible local sample',df)
    if set(df.crop)!=set(CROPS): raise ValueError('Required crops missing after normalization; inspect source crop labels.')
    if df.query_type.nunique()<2: raise ValueError('Not enough usable classes.')
    df['state']=df.state.str.title()
    df['question_length']=df.question.str.split().str.len()
    df['answer_length']=df.answer.str.split().str.len()
    df['chemical_mentions']=df.answer.map(lambda t:'|'.join(x for x in CHEMICAL_TERMS if re.search(r'\b'+re.escape(x)+r'\b',t,re.I)))
    # Withhold entire historic answers, rather than relying on incomplete chemical/name masking.
    df['answer']='[Historical answer withheld: unverified treatments and personal details may be present.]'
    df['source']='KCC Cleaned English Dataset'
    return df.reset_index(drop=True),log,before,grouped_before
def main():
    p=argparse.ArgumentParser(); p.add_argument('--input',type=Path,default=RAW/'kcc.parquet'); p.add_argument('--limit',type=int,default=30000); a=p.parse_args()
    cols=['Crop','QueryType','QueryText','KccAns','StateName']
    df=pd.read_parquet(a.input,columns=cols) if a.input.suffix=='.parquet' else pd.read_csv(a.input)
    df,log,before,grouped_before=clean(df,a.limit)
    PROCESSED.mkdir(parents=True,exist_ok=True); ART.mkdir(parents=True,exist_ok=True)
    df.to_csv(PROCESSED/'queries.csv',index=False)
    (ART/'cleaning.json').write_text(json.dumps({'stages':log,'before_class_balance':before,'grouped_class_balance_before':grouped_before,'final_class_balance':df.query_type.value_counts().to_dict(),'data_version':'738ca6fc07497fb40fc9299823cce59c3e0db426','label_mapping':{'Fertilizer Use And Availability':'Nutrient Management','Seeds + Varieties':'Seeds & Varieties','Field Preparation':'Cultural Practices','excluded':'Numeric 187, ambiguous Bio-Pesticides And Bio-Fertilizers, non-target and non-farming categories'},'note':'Non-probability local sample of Indian historical KCC data. Answers withheld.'},indent=2))
if __name__=='__main__': main()
