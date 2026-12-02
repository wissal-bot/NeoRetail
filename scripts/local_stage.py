"""CI fixtures only; does not claim Kafka or MinIO integration."""
from pathlib import Path
import pandas as pd
out=Path('data/staging'); out.mkdir(parents=True,exist_ok=True)
for name in ['customers','products','stores','pos_sales','returns']:
    pd.read_csv(next(Path('data/raw',name).glob('*.csv.gz'))).to_parquet(out/f'{name}.parquet',index=False)
pd.read_json('stream/clickstream.jsonl.gz',lines=True).to_parquet(out/'clickstream.parquet',index=False)
