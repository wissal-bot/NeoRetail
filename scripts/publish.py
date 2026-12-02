import json
from pathlib import Path
import duckdb
import pandas as pd
from lakehouse.delta import publish

def main():
    catalog=[]
    for p in sorted(Path('data/staging').glob('*.parquet')):
        frame=pd.read_parquet(p)
        catalog.append(dict(zone='bronze',table=p.stem,rows=len(frame),version=publish('bronze',p.stem,frame)))
    with duckdb.connect('data/neoretail.duckdb',read_only=True) as c:
        for (name,) in c.execute("select table_name from information_schema.tables where table_schema='main'").fetchall():
            if name.startswith(('stg_','int_')): zone='silver'
            elif name.startswith(('dim_','fct_','gold_','customers_history','products_history')): zone='gold'
            else: continue
            frame=c.table(name).df()
            catalog.append(dict(zone=zone,table=name,rows=len(frame),version=publish(zone,name,frame)))
    Path('data/catalog.json').write_text(json.dumps(catalog,indent=2))
    print(json.dumps(catalog,indent=2))
if __name__=='__main__': main()
