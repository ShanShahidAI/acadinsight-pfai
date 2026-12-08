from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'Layer2'
UI = ROOT / 'Layer1'
RAW = DATA / 'dataset' / 'StudentPerformanceFactors.csv'
SEED = 42
NUMERIC = ['Hours_Studied','Attendance','Previous_Scores','Sleep_Hours','Tutoring_Sessions','Physical_Activity']
CATEGORICAL = ['Motivation_Level','Access_to_Resources','Parental_Involvement','Teacher_Quality']
FEATURES = NUMERIC + CATEGORICAL
LABELS = ['Needs support','Developing','Strong']
PORT = 5000
