"""V8: conversational clarifications only when needed, no repeated overview."""
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.routers.routes import visits
from answer_checks import assert_answer

@pytest.fixture(scope='module')
def client():
    with TestClient(app) as c:
        yield c

@pytest.fixture(autouse=True)
def clear():
    visits.clear()

def ask(client,q,prev=None,period=None):
    b={'query':q}
    if prev: b.update(crop_context=prev['crop'],previous_question=prev['context_query'])
    if period: b['greeting_period']=period
    r=client.post('/api/v1/chat',json=b)
    assert r.status_code==200,r.text
    return r.json()['data']

def clarification(d,crop):
    assert d['status']=='needs_detail' and d['crop']==crop
    assert not d['steps'] and not d['sources'] and not d['issue']
    assert '?' in d['message'] and d['prediction'] is None

def test_reported_conversation(client):
    r=ask(client,'hi',period='morning')
    assert r['status']=='needs_crop' and r['choices']==['Wheat','Rice','Cotton']
    assert r['message'].startswith('Good morning!')
    r=ask(client,'Wheat',r);clarification(r,'wheat')
    r=ask(client,'my weat croo has some issue',r);clarification(r,'wheat')
    assert 'changes' in r['message']
    r=ask(client,'yellow patches',r);assert_answer(r,'Yellow patches and leaf yellowing')
    assert r['follow_up'] and 'patches' in r['follow_up']
    r=ask(client,'flat marks',r);assert_answer(r,'Yellow patches and leaf yellowing')
    assert 'older' in r['follow_up']
    r=ask(client,'both new and old leaves',r);assert_answer(r,'Yellow patches and leaf yellowing')
    assert 'both new and old' in r['message']
    assert not r['follow_up']

@pytest.mark.parametrize('crop,query,issue',[
 ('Wheat','yellow stripes','Yellow rust'),
 ('Rice','very slow grouth','Slow growth or poor establishment'),
 ('Cotton','white insects and sticky leaves','Whitefly'),
])
def test_crop_vague_then_specific(client,crop,query,issue):
    a=ask(client,crop);clarification(a,crop.lower())
    b=ask(client,'my crop has some problems',a);clarification(b,crop.lower())
    c=ask(client,query,b);assert_answer(c,issue)

def test_part_only_then_symptom(client):
    r=ask(client,'wheat')
    r=ask(client,'something is wrong',r);clarification(r,'wheat')
    r=ask(client,'some problem',r);clarification(r,'wheat')
    assert r['choices']==['Leaves','Stems','Roots','Whole plant']
    r=ask(client,'Leaves',r);clarification(r,'wheat')
    assert 'leaves look like' in r['message']
    r=ask(client,'Yellow leaves',r);assert_answer(r,'Yellow patches and leaf yellowing')

def test_preserve_symptom_before_crop(client):
    r=ask(client,'I have yellow stripes on leaves')
    assert r['status']=='needs_crop'
    r=ask(client,'wheat',r);assert_answer(r,'Yellow rust')
    assert 'yellow stripes' in r['context_query']
    assert 'powder' in r['follow_up']
    r=ask(client,'yes',r);assert_answer(r,'Yellow rust')
    assert 'powder when rubbed' in r['context_query']
    assert not r['follow_up']

def test_rice_follow_up_one_question(client):
    r=ask(client,'rice')
    r=ask(client,'my crop is not growing',r);assert_answer(r,'Slow growth or poor establishment')
    assert 'days or weeks' in r['follow_up'] and 'leaves' not in r['follow_up']
    r=ask(client,'20 days',r);assert_answer(r,'Slow growth or poor establishment')
    assert 'leaves' in r['follow_up'] and 'days or weeks' not in r['follow_up']
    r=ask(client,'green leaves',r);assert_answer(r,'Slow growth or poor establishment')
    assert 'weeds' in r['follow_up']
    r=ask(client,'water is normal',r);assert_answer(r,'Slow growth or poor establishment')
    assert not r['follow_up']

@pytest.mark.parametrize('period,prefix',[('morning','Good morning!'),('afternoon','Good afternoon!'),('evening','Good evening!'),('night','Hello!')])
def test_local_time_greeting(client,period,prefix):
    assert ask(client,'hi',period=period)['message'].startswith(prefix)

def test_reply_salam(client):
    assert ask(client,'Assalam o Alaikum')['message'].startswith('Wa Alaikum Assalam!')

def test_crop_switch_resets_case(client):
    r=ask(client,'wheat leaves have yellow stripes');assert_answer(r,'Yellow rust')
    r=ask(client,'rice',r);clarification(r,'rice')
    assert 'wheat' not in r['context_query']
    r=ask(client,'slow growth',r);assert_answer(r,'Slow growth or poor establishment')

def test_deliberate_general_care(client):
    r=ask(client,'how to care for wheat');assert_answer(r,'Wheat crop care')
    assert r['follow_up']

def test_direct_question_not_forced_into_dialogue(client):
    r=ask(client,'cotton bollworms in my bolls')
    assert_answer(r)
    assert r['crop']=='cotton'

def test_no_topic_unknown_ask_next(client):
    r=ask(client,'cotton strange changes in field')
    assert_answer(r,'Cotton crop care')
    assert r['follow_up']

def test_greeting_after_previous_case(client):
    r=ask(client,'wheat leaves have yellow stripes')
    assert_answer(r,'Yellow rust')
    r=ask(client,'hi',r,period='afternoon')
    assert r['crop']=='wheat' and r['context_query']=='wheat'
    r=ask(client,'my plants have yellow patches',r)
    assert_answer(r,'Yellow patches and leaf yellowing')
    assert 'stripes' not in r['context_query']
