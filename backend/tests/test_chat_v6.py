"""Varied rough-question tests; no live external/local LLM server required."""
import pytest
from answer_checks import assert_answer
from fastapi.testclient import TestClient
from app.main import app
from app.routers.routes import visits
from app.services.query_normalizer import normalize

@pytest.fixture(scope='module')
def client():
    with TestClient(app) as c: yield c
@pytest.fixture(autouse=True)
def reset():
    visits.clear()

def ask(client,q,prev=None):
    body={'query':q}
    if prev: body.update(crop_context=prev['crop'],previous_question=prev['context_query'])
    r=client.post('/api/v1/chat',json=body)
    assert r.status_code==200,r.text
    return r.json()['data']

@pytest.mark.parametrize('q,issue',[
 ('whet leefs yeloo strpes','Yellow rust'),
 ('my rice cropp grouth vry low','Slow growth or poor establishment'),
 ('whaet yelw paches both old new leavs','Yellow patches and leaf yellowing'),
 ('cottn leavs curly and small white bugs','Whitefly'),
 ('gandum ke patay peelay hain kya karu','Yellow patches and leaf yellowing'),
 ('chawal ki fasal barh nahi rahi','Slow growth or poor establishment'),
 ('kapas ke patay peelay hain','Yellow leaf investigation'),
 ('rice harvst when?','Harvest readiness'),
 ('wheat stroage after cuting','Drying and grain storage'),
 ('cotten bolls falling down','Bud and boll shedding'),
 ('rice dead hart central shoot dry','Stem borer symptoms'),
 ('wheat black powder heads','Loose smut symptoms'),
 ('wheat brown spots yellow halo','Tan spot symptoms'),
 ('my cotton seed not sprouting','Seed germination and establishment'),
 ('cottn germnaton low','Seed germination and establishment'),
 ('rice plants sheath blight','Sheath blight symptoms'),
 ('rice hoperburn brown planthopper','Brown planthopper symptoms'),
 ('cotton jasssid damages leaf','Jassid (leafhopper) symptoms'),
 ('wheat white powdr on leavs','Powdery mildew symptoms'),
 ('cottn mealybug white cottony clusters','Mealybug symptoms'),
 ('cotton yield low','Cotton yield and crop planning'),
 ('how store rice grain after harvest','Dry and safely store rice grain'),
 ('cotton crop picking when','Cotton picking and maturity'),
 ('rice plants yellow leaves','Yellow leaf investigation')
])
def test_rough_queries(client,q,issue):
    d=ask(client,q)
    assert_answer(d,issue)

def test_compound(client):
    d=ask(client,'what fertilizr and irigaton for wheet')
    assert_answer(d)
    assert any('water' in s['topics'] or 'first_water' in s['topics'] for s in d['sources'])
    assert any('nutrient' in s['topics'] for s in d['sources'])

def test_calculation(client):
    d=ask(client,'wheat 3 acres 40 kg seed per acre how much seed')
    assert d['status']=='answered' and d['response_kind']=='calculation' and '120 kg' in d['message']
    assert not d['sources']
    assert ask(client,'wheat 3 acres how much seed')['response_kind']!='calculation'

def test_live_data_limits(client):
    d=ask(client,'today wheet market price')
    assert d['status']=='no_evidence' and 'live weather or market-price' in d['message']
    d=ask(client,'rice weather tomorrow')
    assert d['status']=='no_evidence'

def test_unrelated_not_corrected(client):
    assert normalize('nice weather and phone password')=='nice weather and phone password'
    assert ask(client,'rice how change phone password')['status']=='no_evidence'


def test_local_retrieval_no_external_model(client):
    d=ask(client,'rice harvest when')
    assert d['generation_mode']=='local retrieval + source-linked response'
    assert_answer(d)
