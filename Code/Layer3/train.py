"""Compare on validation, save winners, evaluate winners on untouched test data."""
import json, time, joblib, sklearn
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, confusion_matrix, classification_report, mean_absolute_error, mean_squared_error, r2_score, silhouette_score
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from config import DATA, FEATURES, NUMERIC, LABELS, SEED
from preprocessing import load_data, preprocessor

def save_json(name,obj):
    (DATA/'results'/name).write_text(json.dumps(obj,indent=2,allow_nan=False),encoding='utf-8')

def cm_metrics(y,p):
    return dict(accuracy=accuracy_score(y,p),f1_macro=f1_score(y,p,average='macro'),precision_macro=precision_score(y,p,average='macro',zero_division=0),recall_macro=recall_score(y,p,average='macro',zero_division=0))

def reg_metrics(y,p):
    return dict(mae=mean_absolute_error(y,p),rmse=float(np.sqrt(mean_squared_error(y,p))),r2=r2_score(y,p))

def plot(group,name):
    plt.tight_layout(); plt.savefig(DATA/'figures'/group/name,dpi=130,bbox_inches='tight'); plt.close()

def train_all():
    for folder in ['models','predictions','results','dataset','figures/eda','figures/classification','figures/regression','figures/clustering']:
        (DATA/folder).mkdir(parents=True,exist_ok=True)
    raw,df=load_data(); df.to_csv(DATA/'dataset'/'cleaned_data.csv',index=False)
    train,rest=train_test_split(df,test_size=.30,random_state=SEED,stratify=df.Performance_Category)
    val,test=train_test_split(rest,test_size=.50,random_state=SEED,stratify=rest.Performance_Category)
    schema=[]
    for f in FEATURES:
        s=train[f].dropna(); entry={'name':f,'label':f.replace('_',' '),'type':'number' if f in NUMERIC else 'select'}
        if f in NUMERIC: entry.update(min=int(s.min()),max=int(s.max()),default=int(s.median()),step=1)
        else: entry.update(options=sorted(s.unique().tolist()),default=str(s.mode().iloc[0]))
        schema.append(entry)
    summary={'raw_rows':len(raw),'clean_rows':len(df),'columns':len(raw.columns),'duplicates':int(raw.duplicated().sum()),'missing':int(raw.isna().sum().sum()),'missing_by_column':{k:int(v) for k,v in raw.isna().sum().items()},'removed':len(raw)-len(df),'split':{'train':len(train),'validation':len(val),'test':len(test)},'features':schema,'all_columns':list(raw.columns),'score_mean':float(df.Exam_Score.mean()),'score_min':int(df.Exam_Score.min()),'score_max':int(df.Exam_Score.max()),'distribution':{k:int((df.Performance_Category==k).sum()) for k in LABELS},'correlation':{k:float(v) for k,v in df[NUMERIC+['Exam_Score']].corr()['Exam_Score'].drop('Exam_Score').items()},'preview':df[FEATURES+['Exam_Score','Performance_Category']].head(12).fillna('Missing').to_dict('records')}
    save_json('dataset_summary.json',summary)
    plt.figure(figsize=(8,4)); plt.hist(df.Exam_Score,bins=25,color='#4368ac'); plt.xlabel('Exam score'); plt.ylabel('Students'); plt.title('Exam score distribution'); plot('eda','score_distribution.png')
    plt.figure(figsize=(8,4)); plt.bar(LABELS,summary['distribution'].values(),color=['#db9862','#7894ca','#4d9d88']); plt.ylabel('Students'); plt.title('Performance categories'); plot('eda','categories.png')
    corr=df[NUMERIC+['Exam_Score']].corr(); plt.figure(figsize=(8,6)); plt.imshow(corr,cmap='coolwarm',vmin=-1,vmax=1); plt.colorbar(); plt.xticks(range(len(corr)),corr.columns,rotation=45,ha='right'); plt.yticks(range(len(corr)),corr.columns)
    for i in range(len(corr)):
        for j in range(len(corr)): plt.text(j,i,f'{corr.iloc[i,j]:.2f}',ha='center',va='center',fontsize=8)
    plot('eda','correlation.png')
    classifiers={'Logistic Regression':LogisticRegression(max_iter=1500,class_weight='balanced',random_state=SEED),'Decision Tree':DecisionTreeClassifier(max_depth=6,min_samples_leaf=15,class_weight='balanced',random_state=SEED),'Random Forest':RandomForestClassifier(n_estimators=100,max_depth=10,min_samples_leaf=5,class_weight='balanced',random_state=SEED,n_jobs=2)}
    regressors={'Linear Regression':LinearRegression(),'Decision Tree':DecisionTreeRegressor(max_depth=6,min_samples_leaf=15,random_state=SEED),'Random Forest':RandomForestRegressor(n_estimators=100,max_depth=10,min_samples_leaf=5,random_state=SEED,n_jobs=2)}
    info={'seed':SEED,'features':schema,'labels':LABELS,'split':summary['split'],'category_rule':'Needs support <65; Developing 65–69; Strong >=70. Dataset bands, not official grades.','sklearn_version':sklearn.__version__}
    for task,candidates,target,metrics,primary,maximize,baseline in [('classification',classifiers,'Performance_Category',cm_metrics,'f1_macro',True,DummyClassifier(strategy='most_frequent')),('regression',regressors,'Exam_Score',reg_metrics,'rmse',False,DummyRegressor(strategy='mean'))]:
        rows=[]; fitted={}; base=baseline.fit(train[FEATURES],train[target])
        for name,estimator in candidates.items():
            start=time.perf_counter(); model=Pipeline([('preprocess',preprocessor()),('model',estimator)]); model.fit(train[FEATURES],train[target]); elapsed=time.perf_counter()-start
            row={'model':name,**metrics(val[target],model.predict(val[FEATURES])),'train_'+primary:metrics(train[target],model.predict(train[FEATURES]))[primary],'seconds':round(elapsed,3)}; rows.append(row); fitted[name]=model; print(task,row,flush=True)
        best=sorted(rows,key=lambda r:r[primary],reverse=maximize)[0]['model']; model=fitted[best]; pred=model.predict(test[FEATURES]); result={'winner':best,'selection_metric':primary,'validation':rows,'validation_baseline':metrics(val[target],base.predict(val[FEATURES])),'test':metrics(test[target],pred),'test_baseline':metrics(test[target],base.predict(test[FEATURES]))}
        pd.DataFrame(rows).to_csv(DATA/'results'/f'{task}_results.csv',index=False); pd.DataFrame({'row_index':test.index,'actual':test[target].to_numpy(),'predicted':pred}).to_csv(DATA/'predictions'/f'{task}_predictions.csv',index=False); joblib.dump(model,DATA/'models'/('best_classifier.joblib' if maximize else 'best_regressor.joblib'),compress=3)
        plt.figure(figsize=(8,4)); plt.bar([r['model'] for r in rows],[r[primary] for r in rows],color=['#4b9b86' if r['model']==best else '#7894ca' for r in rows]); plt.ylabel(primary); plt.title('Validation model comparison'); plot(task,'comparison.png')
        if maximize:
            cm=confusion_matrix(test[target],pred,labels=LABELS); result['confusion_matrix']=cm.tolist(); result['report']=classification_report(test[target],pred,labels=LABELS,output_dict=True,zero_division=0)
            plt.figure(figsize=(6,5)); plt.imshow(cm,cmap='Blues'); plt.colorbar(); plt.xticks(range(3),LABELS,rotation=20); plt.yticks(range(3),LABELS); plt.xlabel('Predicted'); plt.ylabel('Actual'); plt.title('Held-out confusion matrix')
            for i in range(3):
                for j in range(3): plt.text(j,i,cm[i,j],ha='center',va='center',color='white' if cm[i,j]>cm.max()/2 else 'black')
            plot(task,'confusion_matrix.png')
        else:
            plt.figure(figsize=(6,5)); plt.scatter(test[target],pred,s=10,alpha=.45,color='#4368ac'); plt.plot([55,100],[55,100],'--',color='#777777'); plt.xlabel('Actual'); plt.ylabel('Predicted'); plt.title('Held-out actual vs predicted'); plot(task,'actual_vs_predicted.png')
        info[task]=result
    rows=[]; models={}
    for k in range(2,6):
        p=Pipeline([('scale',StandardScaler()),('model',KMeans(n_clusters=k,n_init=10,random_state=SEED))]); p.fit(train[NUMERIC]); z=p.named_steps['scale'].transform(val[NUMERIC]); labels=p.predict(val[NUMERIC]); rows.append({'k':k,'silhouette':float(silhouette_score(z,labels)),'inertia':float(p.named_steps['model'].inertia_)}); models[k]=p
    k=max(rows,key=lambda r:r['silhouette'])['k']; p=models[k]; labels=p.predict(df[NUMERIC]); profile=df[NUMERIC].copy(); profile['cluster']=labels; profiles=profile.groupby('cluster').mean().round(2).reset_index(); profiles['count']=profile.groupby('cluster').size().to_numpy(); z=p.named_steps['scale'].transform(test[NUMERIC]); test_sil=float(silhouette_score(z,p.predict(test[NUMERIC])))
    info['clustering']={'winner':f'K-Means (k={k})','k':k,'validation':rows,'test_silhouette':test_sil,'profiles':profiles.to_dict('records'),'features':NUMERIC}
    pd.DataFrame(rows).to_csv(DATA/'results'/'clustering_results.csv',index=False); pd.DataFrame({'row_index':df.index,'cluster':labels}).to_csv(DATA/'predictions'/'cluster_assignments.csv',index=False); joblib.dump(p,DATA/'models'/'best_clustering.joblib',compress=3)
    plt.figure(figsize=(8,4)); plt.plot([r['k'] for r in rows],[r['silhouette'] for r in rows],marker='o'); plt.xticks(range(2,6)); plt.ylabel('Validation silhouette'); plt.xlabel('k'); plot('clustering','silhouette.png')
    plt.figure(figsize=(8,5)); plt.scatter(df.Hours_Studied,df.Attendance,c=labels,cmap='viridis',s=9,alpha=.35); plt.xlabel('Hours studied'); plt.ylabel('Attendance'); plt.title('Cluster projection (2 of 6 features)'); plot('clustering','clusters.png')
    save_json('model_info.json',info); print('Training complete',flush=True); return info

if __name__=='__main__': train_all()
