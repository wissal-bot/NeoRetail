import os, hashlib
from pathlib import Path
import pandas as pd
import s3fs

def fs():
 return s3fs.S3FileSystem(key=os.environ['MINIO_ROOT_USER'],secret=os.environ['MINIO_ROOT_PASSWORD'],endpoint_url=os.getenv('MINIO_ENDPOINT','http://minio:9000'))
def ingest(table, day):
 root=Path(os.getenv('RAW_PATH','/opt/airflow/raw'))
 files=sorted((root/table).glob('*.csv.gz'))
 if not files: raise FileNotFoundError(table)
 df=pd.concat([pd.read_csv(p) for p in files],ignore_index=True)
 for col in ('email_pseudo','phone_pseudo'):
  if col in df: df[col]=df[col].map(lambda v: hashlib.sha256(str(v).encode()).hexdigest() if pd.notna(v) else None)
 s=fs(); s.makedirs('bronze',exist_ok=True)
 with s.open(f'bronze/{table}/dt={day}/data.parquet','wb') as f: df.to_parquet(f,index=False)
 return len(df)
