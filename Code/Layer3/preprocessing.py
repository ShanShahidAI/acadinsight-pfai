"""Prepare data; never fit preprocessing on validation or test rows."""
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from config import RAW, NUMERIC, CATEGORICAL, LABELS

def category(score):
    return LABELS[0] if score < 65 else LABELS[1] if score < 70 else LABELS[2]

def load_data():
    raw = pd.read_csv(RAW)
    clean = raw.drop_duplicates().copy()
    clean = clean[clean.Exam_Score.between(0,100)].reset_index(drop=True)
    clean['Performance_Category'] = clean.Exam_Score.apply(category)
    return raw, clean

def preprocessor():
    numeric = Pipeline([('impute',SimpleImputer(strategy='median')),('scale',StandardScaler())])
    categorical = Pipeline([('impute',SimpleImputer(strategy='most_frequent')),('encode',OneHotEncoder(handle_unknown='ignore',sparse_output=False))])
    return ColumnTransformer([('numbers',numeric,NUMERIC),('categories',categorical,CATEGORICAL)])
