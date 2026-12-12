import os,time
import numpy as np
import pandas as pd
import mlflow, mlflow.sklearn
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier, IsolationForest
from sklearn.metrics import mean_absolute_error, accuracy_score
from xgboost import XGBRegressor
from sqlalchemy import create_engine
from mlflow.tracking import MlflowClient
for i in range(60):
    try:
        MlflowClient().search_experiments(); break
    except Exception:
        time.sleep(5)
else: raise RuntimeError('MLflow unavailable')
r=np.random.default_rng(42); n=4000
wear=r.uniform(0,1,n); load=r.uniform(.3,1,n)
d=pd.DataFrame(dict(temperature=45+30*wear+10*load+r.normal(0,2,n), vibration=1+5*wear+r.normal(0,.3,n), load=load, rpm=1000+500*load+r.normal(0,20,n), operating_hours=wear*1000))
d['availability']=np.clip(.99-.2*wear+r.normal(0,.02,n),0,1); d['performance']=np.clip(.95-.15*wear+r.normal(0,.02,n),0,1); d['quality']=np.clip(.99-.08*wear+r.normal(0,.01,n),0,1)
d['oee']=d.availability*d.performance*d.quality; d['energy']=20+60*load+15*wear+r.normal(0,2,n); d['fault']=(wear+r.normal(0,.08,n)>.8).astype(int); d['rul']=np.maximum(0,1000*(1-wear)+r.normal(0,25,n))
features=['temperature','vibration','load','rpm','operating_hours']; x=d[features]; split=3200
for name,model,target in [('plant-efficiency',RandomForestRegressor(n_estimators=50,random_state=42),'oee'),('energy',XGBRegressor(n_estimators=50,n_jobs=2),'energy'),('asset-health',IsolationForest(random_state=42),None),('fault',RandomForestClassifier(n_estimators=50,random_state=42),'fault'),('maintenance',XGBRegressor(n_estimators=50,n_jobs=2),'rul')]:
    mlflow.set_experiment(name)
    with mlflow.start_run():
        model.fit(x.iloc[:split],d[target].iloc[:split]) if target else model.fit(x.iloc[:split][d.fault.iloc[:split]==0])
        pred=model.predict(x.iloc[split:]); mlflow.log_param('synthetic',True)
        if target: mlflow.log_metric('accuracy' if target=='fault' else 'mae',accuracy_score(d[target].iloc[split:],pred) if target=='fault' else mean_absolute_error(d[target].iloc[split:],pred))
        info=mlflow.sklearn.log_model(model,'model',registered_model_name=name,input_example=x.iloc[:3]); versions=MlflowClient().search_model_versions(f"name='{name}'"); version=next(v.version for v in versions if v.run_id==info.run_id); MlflowClient().set_registered_model_alias(name,'demo',version)
        d[name+'_prediction']=model.predict(x)
d['asset_id']=['A%02d'%(i%20+1) for i in range(n)]; d.to_sql('sensor_demo',create_engine(os.environ['DATABASE_URL']),if_exists='replace',index=False)
