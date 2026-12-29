"""New, concept-level coverage tests, using varied natural farmer wording."""
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.routers.routes import visits
from answer_checks import assert_answer

@pytest.fixture(scope='module')
def client():
    with TestClient(app) as c: yield c

CASES=[
('what is issue in rice crop , because it is not growing on normal ratio','Slow growth or poor establishment'),
('my paddy plants are not developing','Slow growth or poor establishment'),
('gandum seeds go too deep when sowing','Wheat sowing depth and emergence'),
('wheat stem rust black marks','Possible stem rust (black rust)'),
('wheat crop has fallen over after heavy rain','Wheat crop falling over'),
('when first irrigation for wheat after rice','First irrigation and critical stages'),
('how much seed per acre for rainfed wheat','Wheat seed rate and plant population'),
('wheat heads have pink mold','Possible Fusarium head blight'),
('wheat high temperature heat stress','Wheat heat stress and late sowing'),
('rice leaves folded into tubes with silk','Rice leaf folder'),
('chawal false smut balls on grain','Possible rice false smut'),
('rice seedlings abnormally tall and pale','Possible bakanae disease'),
('rice crop yellow orange leaves tungro','Possible rice tungro or virus-like symptoms'),
('rice how to save irrigation water','Saving irrigation water in rice'),
('rice crop flooded too much water','Rice water depth and uneven fields'),
('rice direct seeding versus transplant','Direct-seeded rice'),
('what nursery age for rice transplanting','Rice nursery and transplanting'),
('too many rats cutting rice plants','Rice rodent damage'),
('how store paddy grain moisture','Dry and safely store rice grain'),
('cotton bolls are black and rotting','Possible cotton boll rot'),
('cottn seedling roots have galls','Possible cotton root-knot nematodes'),
('cotton wilt with brown inside the stem','Possible cotton Fusarium wilt'),
('cotton leaves yellow between the veins','Possible cotton Verticillium wilt'),
('cotton angular leaf spot black arm','Possible cotton bacterial blight'),
('cotton seedlings are dying at emergence','Cotton seedling rot and damping-off'),
('cotton green caterpillars chewing leaves','Cotton leaf-eating caterpillars'),
('cotton how to rotate crops','Cotton rotation for root health and pests'),
('cotton watering during flowering','Cotton water during flowering and boll growth'),
('cotton how to keep lint clean picking','Cotton picking and clean lint'),
('how manage cotton fertilizer schedule','Cotton balanced nutrient planning'),
('cotton strange changes in field','Cotton crop care'),
('rice help with strange damage','Rice crop care'),
('wheat how to care for crop','Wheat crop care'),
]
@pytest.mark.parametrize('q,issue',CASES)
def test_new_question(client,q,issue):
    visits.clear()
    d=client.post('/api/v1/chat',json={'query':q}).json()['data']
    assert_answer(d,issue)

def test_spray_not_guess(client):
    visits.clear()
    q='which spray for yellow stripe rust on wheat'
    d=client.post('/api/v1/chat',json={'query':q}).json()['data']
    assert_answer(d,'Yellow rust')
    assert any('spray_safety' in s['topics'] for s in d['sources'])
    assert any('label' in s['text'].lower() for s in d['steps'])
