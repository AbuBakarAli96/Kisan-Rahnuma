import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.routers.routes import visits
from app.core.config import ART
@pytest.fixture(scope='module')
def client():
    with TestClient(app) as c: yield c
@pytest.fixture(autouse=True)
def reset_rate(): visits.clear()
def post(c,path,body): return c.post('/api/v1/'+path,json=body)
def test_health(client):
    r=client.get('/api/v1/health'); assert r.status_code==200 and r.json()['data']['status']=='ready'
    data=r.json()['data']; assert data['csv_loaded'] and data['data_storage']=='csv+pandas' and data['data_rows']==30000
def test_model(client):
    r=post(client,'predict',{'crop':'wheat','description':'wheat rust disease control in leaves'}); assert r.status_code==200
    d=r.json()['data']; assert 0<=d['confidence']<=1 and len(d['top3'])==3
    m=client.get('/api/v1/meta/options').json()['data']['model']; assert m['macro_f1']>m['baseline_macro_f1']
@pytest.mark.parametrize('body',[{'crop':'wheat','description':''},{'crop':'wheat','description':'crop bad'},{'crop':'wheat','description':'x'*5000},{'crop':'potato','description':'leaves are yellow'},{'crop':'wheat','description':'12345678901'},{'crop':'rice','description':'brown spots on leaves','extra':'reject'}])
def test_validation(client,body):
    r=post(client,'predict',body); assert r.status_code==422 and r.json()['error']['code']=='VALIDATION_ERROR'
def test_filters(client):
    for crop in ['wheat','rice','cotton']:
        n=client.get('/api/v1/stats/summary',params={'crop':crop}).json()['data']['total_queries']
        r=client.get('/api/v1/queries',params={'crop':crop,'page_size':5}).json()['data']
        assert n>0 and r['total']==n and all(x['crop']==crop for x in r['rows'])
def test_search_literal(client):
    r=client.get('/api/v1/queries',params={'search':"(?P<bad>[invalid regex"}); assert r.status_code==200 and r.json()['data']['total']==0
    assert client.get('/api/v1/queries').json()['data']['total']>0
def test_chart_counts(client):
    s=client.get('/api/v1/stats/summary').json()['data']; c=client.get('/api/v1/stats/charts').json()['data']
    assert sum(x['value'] for x in c['crop'])==s['total_queries']
def test_rate_limit(client):
    for i in range(31): r=post(client,'predict',{'crop':'wheat','description':'wheat leaves looking unhealthy'})
    assert r.status_code==429
def test_clean_sample():
    import pandas as pd
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'ml/src'))
    from clean import clean
    d=pd.DataFrame([{'Crop':'Paddy','QueryType':'Plant Protection','QueryText':'Brown spots on leaves','KccAns':'answer','StateName':'Punjab'},{'Crop':'Paddy','QueryType':'Plant Protection','QueryText':'Brown spots on leaves','KccAns':'answer','StateName':'Punjab'},{'Crop':'Wheat','QueryType':'Nutrient Management','QueryText':'Leaves are showing yellow tips','KccAns':'answer','StateName':'Punjab'},{'Crop':'Wheat','QueryType':'Plant Protection','QueryText':'','KccAns':'answer','StateName':'Punjab'}])
    # Use small-sample minimum while testing normalizing and duplicate handling.
    d=pd.concat([d]+[pd.DataFrame([{'Crop':'Paddy','QueryType':'Plant Protection','QueryText':f'brown spots on leaves detail {i}','KccAns':'answer','StateName':'Punjab'},{'Crop':'Wheat','QueryType':'Nutrient Management','QueryText':f'yellow tips on leaves detail {i}','KccAns':'answer','StateName':'Punjab'}]) for i in range(21)],ignore_index=True)
    d=pd.concat([d,pd.DataFrame([{'Crop':'Cotton (Kapas)','QueryType':'Plant Protection','QueryText':f'cotton pest infestation detail {i}','KccAns':'answer','StateName':'Punjab'} for i in range(21)])],ignore_index=True)
    result,_,_,_=clean(d,limit=100,min_class=1)
    assert len(result)==65 and result.key.is_unique and set(result.crop)=={'rice','wheat','cotton'}

def test_csv_dataset_parity(client):
    import pandas as pd
    from app.core.config import DATA
    d=pd.read_csv(DATA/'cleaned_queries.csv',keep_default_na=False)
    summary=client.get('/api/v1/stats/summary').json()['data']
    assert len(d)==summary['total_queries']==30000
    assert d.id.is_unique and set(d.crop)=={'wheat','rice','cotton'}
    assert summary['type_count']==d.query_type.nunique()
    assert summary['state_count']==d.state.nunique()
    assert d.question.str.startswith('[Historical question withheld').sum()==548
    meta=client.get('/api/v1/meta/options').json()['data']
    assert meta['data_storage']=='csv+pandas' and meta['data_rows']==len(d)

def test_csv_filter_search_and_sort(client):
    import pandas as pd
    from app.core.config import DATA
    d=pd.read_csv(DATA/'cleaned_queries.csv',keep_default_na=False)
    expected=d.loc[d.crop.eq('cotton') & (d.question.str.contains('pest',case=False,regex=False)|d.query_type.str.contains('pest',case=False,regex=False))].sort_values(['state','id'])
    response=client.get('/api/v1/queries',params={'crop':'cotton','search':'PEST','sort':'state','page':2,'page_size':18}).json()['data']
    assert len(expected)>36
    assert response['total']==len(expected)
    assert [row['id'] for row in response['rows']]==expected.iloc[18:36].id.tolist()
    reverse=client.get('/api/v1/queries',params={'sort':'newest','page_size':3}).json()['data']
    assert [row['id'] for row in reverse['rows']]==[30000,29999,29998]

def test_csv_empty_filters(client):
    for path in ['stats/summary','stats/charts','queries']:
        response=client.get('/api/v1/'+path,params={'state':'no such state'})
        assert response.status_code==200
        data=response.json()['data']
        if path=='stats/summary': assert data['total_queries']==0 and data['top_type'] is None
        elif path=='queries': assert data['total']==0 and not data['rows']
        else: assert sum(x['value'] for x in data['question_length'])==0 and not data['heatmap']

def test_csv_unavailable(client):
    original=app.state.csv_repository
    try:
        app.state.csv_repository=None
        h=client.get('/api/v1/health').json()['data']
        assert h['status']=='degraded' and not h['csv_loaded']
        assert client.get('/api/v1/stats/summary').status_code==503
        assert client.get('/api/v1/queries').status_code==503
    finally:
        app.state.csv_repository=original

def test_csv_read_only(client):
    import hashlib
    from app.core.config import DATA
    paths=[DATA/'cleaned_queries.csv',DATA/'kaggle_queries.csv']
    before=[hashlib.sha256(p.read_bytes()).digest() for p in paths]
    assert client.get('/api/v1/stats/charts',params={'crop':'rice'}).status_code==200
    assert post(client,'chat',{'query':'yellow stripes on wheat leaves and orange pustules'}).status_code==200
    assert before==[hashlib.sha256(p.read_bytes()).digest() for p in paths]

def test_invalid_csv_schema(tmp_path):
    from app.repositories.queries import CsvRepository
    from app.core.config import DATA
    bad=tmp_path/'bad.csv'
    bad.write_text('crop,question\nwheat,test\n')
    with pytest.raises(ValueError,match='Missing columns'):
        CsvRepository(bad)

def test_kaggle_source(client):
    import pandas as pd
    from app.core.config import DATA
    frame=pd.read_csv(DATA/'kaggle_queries.csv',keep_default_na=False)
    assert len(frame)==7949 and frame.query_type.eq('').all() and frame.state.eq('').all()
    for crop in ['wheat','rice','cotton']:
        expected=frame[frame.crop.eq(crop)]
        q={'source':'kaggle','crop':crop}
        s=client.get('/api/v1/stats/summary',params=q).json()['data']
        assert s['total_queries']==len(expected) and s['type_count']==s['state_count']==0
        c=client.get('/api/v1/stats/charts',params=q).json()['data']
        assert sum(x['value'] for x in c['crop'])==len(expected)
        assert c['type']==c['state']==c['heatmap']==[]
        rows=client.get('/api/v1/queries',params={**q,'sort':'question_length','page_size':5}).json()['data']['rows']
        assert all(x['crop']==crop and x['question']=='[Historical text withheld]' for x in rows)
        assert [r['question_length'] for r in rows]==sorted(r['question_length'] for r in rows)

def test_meta_has_real_kaggle_schema(client):
    d=client.get('/api/v1/meta/options').json()['data']
    assert d['kaggle']['columns']==['questions','answers']
    assert d['kaggle']['raw_rows']==178939 and d['kaggle_rows']==7949
    assert d['kaggle_options']['types']==d['kaggle_options']['states']==[]
    assert d['rag']['documents']==112
