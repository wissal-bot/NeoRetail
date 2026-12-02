import os,json
import pandas as pd
from kafka import KafkaConsumer,KafkaProducer
from lakehouse.batch import fs
broker=os.getenv('KAFKA_BOOTSTRAP','localhost:9092')
c=KafkaConsumer('clickstream',bootstrap_servers=broker,group_id='bronze-v1',auto_offset_reset='earliest',enable_auto_commit=False,consumer_timeout_ms=10000)
p=KafkaProducer(bootstrap_servers=broker); s=fs(); s.makedirs('bronze',exist_ok=True)
for m in c:
 try:
  v=json.loads(m.value); assert all(v.get(k) for k in ('event_id','event_ts','event_type'))
 except (ValueError,AssertionError,TypeError):
  p.send('clickstream-dlq',m.value).get(timeout=15)
 else:
  with s.open(f'bronze/clickstream/partition={m.partition}/{m.offset}.parquet','wb') as f: pd.DataFrame([v]).to_parquet(f,index=False)
 c.commit()
c.close(); p.close()
