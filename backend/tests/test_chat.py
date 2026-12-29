from answer_checks import assert_answer
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.routers.routes import visits

@pytest.fixture(scope='module')
def client():
    with TestClient(app) as c: yield c

@pytest.fixture(autouse=True)
def clear_rate(): visits.clear()

def ask(client,q,**kw):
    r=client.post('/api/v1/chat',json={'query':q,**kw})
    assert r.status_code==200,r.text
    return r.json()['data']

@pytest.mark.parametrize('q,crop,issue',[
    ('My wheat leaves have yellow stripes. What should I do?','wheat','Yellow rust'),
    ('My rice leaves have diamond-shaped brown spots. How can I help them?','rice','Rice blast'),
    ('White insects and sticky leaves on my cotton. What should I do?','cotton','Whitefly'),
    ('My rice leaves have round brown spots','rice','Brown spot'),
    ('How do I manage weeds in cotton?','cotton','Weed management')
])
def test_natural_questions(client,q,crop,issue):
    d=ask(client,q)
    assert d['crop']==crop and d['prediction']
    assert_answer(d,issue)

def test_crop_clarification(client):
    d=ask(client,'My plants have yellow stripes')
    assert d['status']=='needs_crop' and d['context_query']
    e=ask(client,'Wheat',previous_question=d['context_query'])
    assert_answer(e,'Yellow rust')
    assert 'yellow stripes' in e['context_query']

def test_followup(client):
    d=ask(client,'My cotton has sticky leaves and whiteflies')
    e=ask(client,'What should I do?',crop_context=d['crop'],previous_question=d['context_query'])
    assert_answer(e,'Whitefly')
    assert 'whiteflies' in e['context_query']

def test_no_unsafe_guess(client):
    d=ask(client,'Wheat how do I change my phone password')
    assert d['status']=='no_evidence' and not d['sources'] and not d['steps']
    d=ask(client,'My tomato leaves have yellow stripes',crop_context='wheat')
    assert d['status']=='needs_crop' and d['crop'] is None
    d=ask(client,'wheat')
    assert d['status']=='needs_detail' and not d['sources'] and d['choices']

def test_greeting(client): assert ask(client,'Hello')['prediction'] is None

def test_chat_validation(client):
    assert client.post('/api/v1/chat',json={'query':'x'*801}).status_code==422
