"""The REST API is the connection between React and the data science code."""
from fastapi import APIRouter, Request, HTTPException, Query
from typing import Literal
import json
import time
import threading
from collections import defaultdict,deque
from ..core.config import ART, DATA
from ..core.errors import ok
from ..schemas.requests import PredictRequest, ChatRequest
from ..services.stats_service import summary, charts
from ..services.chat_service import chat
from ..services.query_normalizer import normalize

router = APIRouter()
Crop = Literal['wheat','rice','cotton']
Source = Literal['labelled','kaggle']
Sort = Literal['id','newest','crop','type','state','question','question_length','answer_length']
visits = defaultdict(deque)
lock = threading.Lock()

def rate(request,route,limit=30):
    now=time.monotonic()
    key=(request.client.host if request.client else 'unknown',route)
    with lock:
        if len(visits)>2000:
            for k in list(visits):
                if not visits[k] or now-visits[k][-1]>60: del visits[k]
            if len(visits)>5000: raise HTTPException(429,'Server busy. Try later.')
        q=visits[key]
        while q and now-q[0]>60: q.popleft()
        if len(q)>=limit: raise HTTPException(429,'Too many requests. Wait a minute.')
        q.append(now)

def repo(request,source='labelled'):
    repository = getattr(request.app.state,'kaggle_repository' if source=='kaggle' else 'csv_repository',None)
    if repository is None: raise HTTPException(503,'CSV is not ready. Restart the backend.')
    return repository

@router.get('/health')
def health(request:Request):
    s=request.app.state
    m=s.predictor is not None
    r=s.retriever is not None
    a=s.csv_repository is not None
    b=s.kaggle_repository is not None
    return ok({'status':'ready' if m and r and a and b else 'degraded','model_loaded':m,
               'index_loaded':r,'csv_loaded':a and b,'data_storage':'csv+pandas',
               'data_rows':s.csv_repository.row_count if a else 0,
               'kaggle_rows':s.kaggle_repository.row_count if b else 0})

@router.get('/meta/options')
def meta(request:Request):
    a=repo(request); b=repo(request,'kaggle')
    return ok({**a.options(),'kaggle_options':b.options(),
               'data_storage':'csv+pandas','data_rows':a.row_count,
               'kaggle_rows':b.row_count,'kaggle':json.loads((ART/'kaggle_cleaning.json').read_text()),
               'model':json.loads((ART/'model_meta.json').read_text()),
               'rag':json.loads((ART/'rag_meta.json').read_text()),
               'documents':json.loads((DATA/'documents.json').read_text())})

@router.get('/stats/summary')
def stats_summary(request:Request,source:Source='labelled',crop:Crop|None=None,
                  type:str|None=Query(None,max_length=100),state:str|None=Query(None,max_length=100)):
    return ok(summary(repo(request,source),crop,type,state))

@router.get('/stats/charts')
def stats_charts(request:Request,source:Source='labelled',crop:Crop|None=None,
                 type:str|None=Query(None,max_length=100),state:str|None=Query(None,max_length=100)):
    return ok(charts(repo(request,source),crop,type,state,source))

@router.get('/queries')
def queries(request:Request,source:Source='labelled',crop:Crop|None=None,
            type:str|None=Query(None,max_length=100),state:str|None=Query(None,max_length=100),
            search:str|None=Query(None,max_length=150),sort:Sort='id',
            page:int=Query(1,ge=1,le=100000),page_size:int=Query(20,ge=1,le=100)):
    return ok(repo(request,source).records(crop,type,state,search,sort,page,page_size))

@router.post('/predict')
def predict(body:PredictRequest,request:Request):
    rate(request,'predict')
    p=request.app.state.predictor
    if p is None: raise HTTPException(503,'Model is not ready.')
    return ok(p.predict(body.crop,normalize(body.description)))

@router.post('/chat')
def farmer_chat(body:ChatRequest,request:Request):
    rate(request,'chat')
    p=request.app.state.predictor
    r=request.app.state.retriever
    if p is None or r is None: raise HTTPException(503,'Model or retrieval index is not ready.')
    return ok(chat(p,r,body.query,body.crop_context,body.previous_question,body.greeting_period))
