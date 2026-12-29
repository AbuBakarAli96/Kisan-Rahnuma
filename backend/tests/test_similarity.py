"""Real score arithmetic, topic matching, and answer-first behavior."""
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.rag.retriever import Retriever, normalized_similarity
from app.routers.routes import visits
from answer_checks import assert_answer

@pytest.fixture(scope='module')
def client():
    with TestClient(app) as c: yield c

def ask(client,query,**context):
    visits.clear()
    response=client.post('/api/v1/chat',json={'query':query,**context})
    assert response.status_code==200
    return response.json()['data']

@pytest.mark.parametrize('q',[
    'my wheat strips are yellow noew a days',
    'my rice cropp grouth vry low',
    'cottn germnaton low',
    'what fertilizr and irigaton for wheet'])
def test_low_lexical_scores_still_provide_grounded_answer(client,q):
    d=ask(client,q)
    assert_answer(d)
    assert any(s['normalized_score']<.75 for s in d['sources'])
    for source in d['sources']:
        w,c,b=source['word_score'],source['character_score'],source['topic_bonus']
        assert abs(source['normalized_score']-normalized_similarity(.60*w+.40*c+b))<=.000001
        assert source['matched_topics']

def test_unknown_uses_crop_guide_not_random_disease(client):
    d=ask(client,'wheat qzxq plmzx')
    assert_answer(d,'Wheat crop care')
    assert d['response_kind']=='triage'

@pytest.mark.parametrize('q',['hello','yellow stripes','wheat how change phone password','wheat 3 acres 40 kg seed per acre how much seed'])
def test_no_fabricated_score(client,q):
    d=ask(client,q)
    assert d['retrieval']['status']=='not_run'
    assert not d['sources']

def test_faiss_sparse_cosine_equivalent():
    r=Retriever()
    a=r.word_scores('yellow wheat rust stripes')
    r.index=None
    b=r.word_scores('yellow wheat rust stripes')
    assert a.keys()==b.keys()
    assert max(abs(a[i]-b[i]) for i in a)<1e-5
