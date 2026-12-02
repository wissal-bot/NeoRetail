from datetime import datetime
from airflow.sdk import dag, task, get_current_context
@dag(dag_id='neoretail_batch',start_date=datetime(2026,1,1),schedule="@daily",catchup=False,default_args={"retries": 2})
def batch():
 @task
 def load(table):
  from lakehouse.batch import ingest
  context = get_current_context()
  day = context.get("ds") or context["dag_run"].start_date.strftime("%Y-%m-%d")
  return ingest(table, day)
 load.expand(table=['customers','products','stores','pos_sales','returns'])
batch()
