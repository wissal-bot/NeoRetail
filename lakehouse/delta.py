import os
from deltalake import write_deltalake, DeltaTable
import pyarrow as pa

def options():
    return {'AWS_ACCESS_KEY_ID':os.environ['MINIO_ROOT_USER'], 'AWS_SECRET_ACCESS_KEY':os.environ['MINIO_ROOT_PASSWORD'], 'AWS_ENDPOINT_URL':os.getenv('MINIO_ENDPOINT','http://localhost:9000'), 'AWS_REGION':'us-east-1','AWS_ALLOW_HTTP':'true','AWS_S3_ALLOW_UNSAFE_RENAME':'true'}

def publish(zone, table, frame):
    from lakehouse.batch import fs
    fs().makedirs(zone,exist_ok=True)
    uri=f's3://{zone}/delta/{table}'
    write_deltalake(uri,pa.Table.from_pandas(frame,preserve_index=False),mode='overwrite',schema_mode='overwrite',storage_options=options())
    return DeltaTable(uri,storage_options=options()).version()
