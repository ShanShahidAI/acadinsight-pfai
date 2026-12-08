import sys, tempfile, unittest, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import database as db
from app import dispatch, initialize, PAGES
from analytics import grade, gpa, subject_result
from preprocessing import category, load_data

class ProjectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory(); cls.old_db=db.DB; db.DB=Path(cls.tmp.name)/'test.db'; cls.predictor=initialize()
    @classmethod
    def tearDownClass(cls):
        db.DB=cls.old_db; cls.tmp.cleanup()
    def request(self,method,path,payload=None,status=200):
        s,m,b=dispatch(method,path,payload or {},self.predictor); self.assertEqual(s,status,b); return json.loads(b) if 'json' in m else b
    def defaults(self): return {f['name']:f['default'] for f in self.predictor.info['features']}
    def test_dataset(self):
        raw,clean=load_data(); self.assertEqual((len(raw),len(clean)),(6607,6606)); self.assertEqual(raw.isna().sum().sum(),235); self.assertEqual(category(65),'Developing')
    def test_pages(self):
        for p in PAGES: self.assertIn(b'AcadInsight',self.request('GET','/'+p))
        self.request('GET','/static/js/main.js'); self.request('GET','/figures/eda/correlation.png'); self.request('GET','/static/../../Layer2/dataset/StudentPerformanceFactors.csv',status=404)
    def test_prediction(self):
        r=self.request('POST','/api/predict',{'features':self.defaults(),'save':True}); self.assertTrue(0<=r['score']<=100); self.assertAlmostEqual(sum(r['probabilities'].values()),1,places=3); self.assertTrue(r['recommendations']); self.assertTrue(any(x['id']==r['id'] for x in self.request('GET','/api/history')))
        self.request('DELETE',f'/api/predictions/{r["id"]}')
    def test_invalid_prediction(self):
        x=self.defaults(); x['Attendance']=120; self.request('POST','/api/predict',{'features':x},400)
    def test_simulation(self):
        a=self.defaults(); b={**a,'Hours_Studied':a['Hours_Studied']+5}; r=self.request('POST','/api/simulate',{'before':a,'after':b}); self.assertAlmostEqual(r['delta'],r['after']['score']-r['before']['score'],places=2)
    def test_student_academic_workflow(self):
        s=self.request('POST','/api/students',{'name':'Demo','sap':'TEST-1','semester':3,'previous_gpa':3,'previous_credits':15})['id']; self.request('POST','/api/students',{'id':s,'name':'Updated','sap':'TEST-1','semester':3,'previous_gpa':3,'previous_credits':15}); sub=self.request('POST','/api/subjects',{'student_id':s,'name':'PFAI','credits':3})['id']
        a=self.request('POST','/api/assessments',{'subject_id':sub,'name':'Mid','obtained':18,'maximum':20,'weight':40})['id']; detail=self.request('GET',f'/api/students/{s}'); self.assertIsNone(detail['gpa']['gpa']); self.request('POST','/api/assessments',{'subject_id':sub,'name':'Final','obtained':45,'maximum':50,'weight':60}); detail=self.request('GET',f'/api/students/{s}'); self.assertEqual(detail['gpa']['gpa'],4); self.assertAlmostEqual(detail['gpa']['cgpa'],3.167,places=3)
        self.request('POST','/api/assessments',{'subject_id':sub,'name':'Extra','obtained':1,'maximum':2,'weight':1},400); self.request('POST','/api/assessments',{'subject_id':sub,'name':'Invalid','obtained':21,'maximum':20,'weight':1},400)
        self.request('POST','/api/attendance',{'subject_id':sub,'date':'2026-12-01','attended':2,'held':3}); self.request('POST','/api/attendance',{'subject_id':sub,'date':'2026-12-02','attended':4,'held':3},400); detail=self.request('GET',f'/api/students/{s}'); self.assertEqual(detail['subjects'][0]['attendance_pct'],66.67)
        self.request('DELETE',f'/api/assessments/{a}'); self.assertIsNone(self.request('GET',f'/api/students/{s}')['gpa']['gpa']); self.request('DELETE',f'/api/students/{s}'); self.request('GET',f'/api/students/{s}',status=400)
    def test_results_and_export(self):
        m=self.request('GET','/api/models'); self.assertEqual(len(m['classification']['validation']),3); self.assertEqual(len(m['regression']['validation']),3); self.assertIn(b'score',self.request('GET','/api/export')); self.request('GET','/api/download/classification_results.csv')
    def test_calculations(self):
        self.assertEqual(grade(85),('A',4.0)); self.assertIsNone(gpa([])['gpa']); self.assertIsNone(subject_result({'assessments':[],'attendance':[]})['attendance_pct'])

if __name__=='__main__': unittest.main()
