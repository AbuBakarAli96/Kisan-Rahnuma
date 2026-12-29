"""20 labelled, authored retrieval probes. Threshold chosen only on first 10 validation probes."""
from pathlib import Path
import sys, json
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from app.rag.retriever import Retriever
from app.core.config import ART,ROOT
PROBES=[
('wheat','yellow stripes orange pustules rust on wheat foliage','Yellow rust'),
('wheat','scattered orange brown dusty rust spots on leaves','Leaf rust'),
('rice','diamond shaped spindle grey brown lesions rice blast','Rice blast'),
('cotton','small whiteflies sticky honeydew leaves stunted','Whitefly'),
('cotton','tiny slender thrips deformed seedlings','Thrips'),
('cotton','pink bollworm larvae inside bolls','Pink bollworm'),
('wheat','best cricket bats and football results',None),
('rice','how do I reset my phone password',None),
('cotton','what is the price of a laptop',None),
('rice','watch movies and buy tickets',None),
('rice','bacterial blight rice foliage','Bacterial blight'),
('rice','rice irrigation water wet dry alternate','Irrigation management'),
('wheat','wheat lower leaves yellow nitrogen deficiency','Possible nitrogen deficiency'),
('cotton','cotton nutrient deficiency nitrogen soil analysis','Possible nutrient deficiency'),
('cotton','green aphids and honeydew on cotton leaves','Cotton aphid'),
('rice','plant hopper stem borer leaf folder insect pests','Rice insect pests'),
('wheat','aphid sucking insects wheat crop pest','Wheat aphid'),
('cotton','how do I cook pasta for dinner',None),
('rice','football goal keeper training',None),
('wheat','what is the capital of Japan',None)
]
def main():
    r=Retriever()
    results=[]
    for crop,text,expected in PROBES:
        hits=r.search(crop,text,k=3)
        found=[h['problem'] for h in hits]
        results.append({'crop':crop,'question':text,'expected':expected,'retrieved':found,
                        'pass':expected in found if expected else not hits})
    report={'threshold':.12,'correct':sum(x['pass'] for x in results),'total':len(results),
            'probes':results,'limitation':'Authored lexical retrieval checks, not independent farm diagnostic accuracy.'}
    (ROOT/'ml/reports/retrieval_evaluation.json').write_text(json.dumps(report,indent=2))
    print(report['correct'], '/', report['total'])
if __name__=='__main__':main()
