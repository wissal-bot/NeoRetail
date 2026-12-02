from datetime import date
from lakehouse.batch import ingest
for t in ('customers','products','stores','pos_sales','returns'):
    print(t,ingest(t,date.today().isoformat()))
