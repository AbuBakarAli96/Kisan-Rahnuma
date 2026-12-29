import json, joblib, os
from ..core.config import ART
class Predictor:
    def __init__(self,model_path=ART/'model.joblib'):
        self.model=joblib.load(model_path)
        self.meta=json.loads((ART/'model_meta.json').read_text())
        self.threshold=float(os.getenv('MIN_MODEL_CONFIDENCE') or self.meta['min_confidence'])
    def predict(self,crop,text):
        p=self.model.predict_proba([f'crop_{crop} {text}'])[0]
        top=p.argsort()[::-1][:3]
        return {'label':str(self.model.classes_[top[0]]),'confidence':float(p[top[0]]),'top3':[{'label':str(self.model.classes_[i]),'confidence':float(p[i])} for i in top],'threshold':self.threshold}
