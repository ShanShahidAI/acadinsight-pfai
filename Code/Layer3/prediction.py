"""Load trusted local fitted pipelines once; use identical features at inference."""
import json, math, joblib
import pandas as pd
from config import DATA, FEATURES, NUMERIC

class Predictor:
    def __init__(self):
        self.info=json.loads((DATA/'results/model_info.json').read_text(encoding='utf-8'))
        self.classifier=joblib.load(DATA/'models/best_classifier.joblib')
        self.regressor=joblib.load(DATA/'models/best_regressor.joblib')
        self.cluster=joblib.load(DATA/'models/best_clustering.joblib')

    def validate(self, values):
        clean={}
        for f in self.info['features']:
            name=f['name']; value=values.get(name)
            if f['type']=='number':
                try: value=float(value)
                except (ValueError,TypeError): raise ValueError(f'{f["label"]} must be numeric')
                if not math.isfinite(value) or not f['min']<=value<=f['max'] or not value.is_integer():
                    raise ValueError(f'{f["label"]} must be a whole number from {f["min"]} to {f["max"]}')
                clean[name]=int(value)
            else:
                if value not in f['options']: raise ValueError(f'Choose a valid {f["label"]}')
                clean[name]=value
        return clean

    def predict(self, values):
        clean=self.validate(values); frame=pd.DataFrame([clean],columns=FEATURES)
        score=float(self.regressor.predict(frame)[0]); category=str(self.classifier.predict(frame)[0]); probs=self.classifier.predict_proba(frame)[0]
        cluster=int(self.cluster.predict(frame[NUMERIC])[0])
        return {'score':round(max(0,min(100,score)),2),'category':category,'probabilities':{str(k):round(float(v),4) for k,v in zip(self.classifier.classes_,probs)},'cluster':cluster,'inputs':clean,'models':{'classification':self.info['classification']['winner'],'regression':self.info['regression']['winner']}}
