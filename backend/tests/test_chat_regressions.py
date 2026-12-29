"""Regression tests for real user-reported conversation failures and paraphrased variants."""
import pytest
from answer_checks import assert_answer
from app.main import app
from fastapi.testclient import TestClient
from app.routers.routes import visits
@pytest.fixture(scope='module')
def client():
    with TestClient(app) as c: yield c
@pytest.fixture(autouse=True)
def clear(): visits.clear()
def ask(c,q,prev=None):
    body={'query':q}
    if prev: body.update(crop_context=prev['crop'],previous_question=prev['context_query'])
    r=c.post('/api/v1/chat',json=body)
    assert r.status_code==200,r.text
    return r.json()['data']
def test_reported_conversation(client):
    questions=[
        ('my wheat strips are yellow noew a days','Yellow rust'),
        ('yellow patches on leaves , all new and old leave have yellow patches , soil is normal','Yellow patches and leaf yellowing'),
        ('wheat yellow leaves problem','Yellow patches and leaf yellowing'),
        ('yellow patches','Yellow patches and leaf yellowing'),
        ('My wheat leaves have yellow stripes. What should I do?','Yellow rust'),
        ('What should i do ? my rice crop has grouth rate so small.','Slow growth or poor establishment')]
    r=None
    for q,expected in questions:
        r=ask(client,q,r);assert_answer(r,expected)
        if 'soil is normal' in q:
            assert 'new' in r['context_query'] and 'old' in r['context_query']
            assert 'soil is normal' in r['context_query']
            assert 'stripe rust' not in (r['issue'] or '').lower()
        if 'grouth' in q: assert 'wheat' not in r['context_query']
    r=ask(client,'my rice is 20 days old, leaves are green',r)
    assert_answer(r,'Slow growth or poor establishment')
    assert '20 days' in r['context_query'] and 'green' in r['context_query']
    assert 'How old' not in (r['follow_up'] or '')
@pytest.mark.parametrize('q,expected',[
    ('My wheet leafs have yelow paches','Yellow patches and leaf yellowing'),
    ('Paddy plants are not growing and remain small','Slow growth or poor establishment'),
    ('Cotton is growing slowly and plants are small','Slow growth or poor establishment'),
    ('When should I sow wheat?','Wheat planting and variety choice'),
    ('What time should I sow wheat?','Wheat planting and variety choice'),
    ('What can I do about weeds in rice?','Weed competition and poor growth'),
    ('How to control weeds in wheat?','Weed management'),
    ('Wheat leaves have no yellow stripes, only yellow patches','Yellow patches and leaf yellowing')
])
def test_paraphrases(client,q,expected):
    r=ask(client,q); assert_answer(r,expected)
def test_explicit_new_topic(client):
    first=ask(client,'wheat leaves have yellow stripes'); assert_answer(first)
    next=ask(client,'When should I sow wheat?',first);assert_answer(next,'Wheat planting and variety choice')
    assert 'yellow stripes' not in next['context_query']
def test_unrelated_followup(client):
    first=ask(client,'rice crop slow growth'); assert_answer(first)
    r=ask(client,'how do I change my phone password?',first)
    assert r['status']=='no_evidence' and not r['steps']
def test_crop_clarify_non_exact(client):
    first=ask(client,'my plants grow slowly and are very small')
    assert first['status']=='needs_crop'
    r=ask(client,'rice',first);assert_answer(r,'Slow growth or poor establishment')
    assert 'slow' in r['context_query']
