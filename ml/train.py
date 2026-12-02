from pathlib import Path
import duckdb, mlflow, numpy as np, pandas as pd
from xgboost import XGBRegressor
from sklearn.metrics import mean_absolute_error
with duckdb.connect('data/neoretail.duckdb',read_only=True) as c:
    d=c.sql('select * from gold_daily order by day').df()
x=np.arange(len(d)).reshape(-1,1); y=d.units.to_numpy(); split=int(len(d)*.8)
assert split>0 and split<len(d)
mlflow.set_tracking_uri('sqlite:///data/mlflow.db'); mlflow.set_experiment('demand')
with mlflow.start_run():
    m=XGBRegressor(n_estimators=60,max_depth=2,learning_rate=.05,random_state=42,n_jobs=2).fit(x[:split],y[:split]); pred=m.predict(x[split:]).clip(0)
    mae=mean_absolute_error(y[split:],pred); mape=float(np.mean(abs(y[split:]-pred)/np.maximum(abs(y[split:]),1))*100)
    mlflow.log_metrics({'mae':mae,'mape_pct':mape,'baseline_mae':mean_absolute_error(y[split:],np.repeat(y[split-1],len(pred)))})
    mlflow.log_param('split','chronological_80_20')
    mlflow.log_metric('baseline_mape_pct',float(np.mean(abs(y[split:]-y[split-1])/np.maximum(abs(y[split:]),1))*100))
    d['forecast']=np.nan; d.loc[d.index[split:],'forecast']=pred
    d.to_csv('data/forecast.csv',index=False)
    m.fit(x,y)
    info=mlflow.xgboost.log_model(m,name="model",registered_model_name="neoretail_demand")
    Path("data/model_uri.txt").write_text(info.model_uri)
    future=pd.DataFrame({'day':pd.date_range(pd.Timestamp(d.day.max())+pd.Timedelta(days=1),periods=14),'forecast':m.predict(np.arange(len(d),len(d)+14).reshape(-1,1)).clip(0)})
    future.to_csv('data/future.csv',index=False)
    print({'mae':mae,'mape_pct':mape})
with duckdb.connect('data/neoretail.duckdb') as c:
    c.register('future_frame',future); c.execute('create or replace table gold_forecast as select * from future_frame')
