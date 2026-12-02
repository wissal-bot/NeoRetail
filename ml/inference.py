from pathlib import Path
import duckdb, mlflow, numpy as np, pandas as pd
mlflow.set_tracking_uri('sqlite:///data/mlflow.db')
model=mlflow.pyfunc.load_model(Path('data/model_uri.txt').read_text().strip())
with duckdb.connect('data/neoretail.duckdb') as db:
    n,last=db.execute('select count(*),max(day) from gold_daily').fetchall()[0]
    future=pd.DataFrame({'day':pd.date_range(pd.Timestamp(last)+pd.Timedelta(days=1),periods=14),'forecast':np.asarray(model.predict(np.arange(n,n+14).reshape(-1,1))).clip(0)})
    db.register('predictions',future)
    db.execute('create or replace table gold_forecast as select * from predictions')
    future.to_csv('data/future.csv',index=False)
