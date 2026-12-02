from pathlib import Path
import pandas as pd
from lakehouse.batch import fs
s=fs(); out=Path('data/staging'); out.mkdir(parents=True,exist_ok=True)
for t in ('customers','products','stores','pos_sales','returns'):
    files=sorted(s.glob(f'bronze/{t}/dt=*/data.parquet'))
    if not files: raise RuntimeError(f'Missing {t}')
    with s.open(files[-1],'rb') as f: pd.read_parquet(f).to_parquet(out/f'{t}.parquet',index=False)
files=s.glob('bronze/clickstream/partition=*/*.parquet')
frames=[]
for path in files:
    with s.open(path,'rb') as f: frames.append(pd.read_parquet(f))
if frames:
    pd.concat(frames,ignore_index=True).drop_duplicates('event_id').to_parquet(out/'clickstream.parquet',index=False)
else:
    pd.DataFrame(columns=['event_id','event_ts','customer_id','event_type']).to_parquet(out/'clickstream.parquet',index=False)
