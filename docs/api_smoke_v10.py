"""Actual FastAPI health, chat context, predictions, and bundled media smoke test."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from fastapi.testclient import TestClient
from app.main import app
with TestClient(app) as client:
    health=client.get('/api/v1/health').json()['data']
    assert health['status']=='ready',health
    def query(q,context=None,previous=None):
        r=client.post('/api/v1/chat',json={'query':q,'crop_context':context,'previous_question':previous})
        assert r.status_code==200,r.text
        return r.json()['data']
    first=query('Wheat')
    assert first['crop']=='wheat'
    wheat=query('yellow patches',first['crop'],first['context_query'])
    assert wheat['crop']=='wheat' and wheat['issue'] and wheat['sources'],wheat
    rice=query('my rice crop has slow growth')
    assert rice['crop']=='rice' and rice['steps'],rice
    follow=query('soil is normal',wheat['crop'],wheat['context_query'])
    assert follow['crop']=='wheat',follow
    cotton=query('cotton leaves curling')
    assert cotton['crop']=='cotton' and cotton['steps']
    pred=client.post('/api/v1/predict',json={'crop':'wheat','description':'yellow rust stripes'}).json()
    assert pred['success'],pred
    stats=client.get('/api/v1/stats/summary?source=kaggle').json()
    assert stats['success'] and stats['data']['total_queries']>0
    root=client.get('/')
    assert root.status_code==200 and 'Kisan Rahnuma' in root.text
    media=next((Path(__file__).resolve().parents[1]/'frontend/dist/assets').glob('farm-loop-*.mp4'))
    r=client.get('/assets/'+media.name,headers={'range':'bytes=0-1023'})
    assert r.status_code==206 and len(r.content)==1024 and r.headers['content-type']=='video/mp4',r.headers
    print('PASS: API ready, wheat/rice/cotton queries, reopened wheat context, ML prediction, dashboard data, production React entry point, and MP4 byte-range serving.')
