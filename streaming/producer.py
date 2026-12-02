import json,uuid,os
from datetime import datetime,timezone
from kafka import KafkaProducer
p=KafkaProducer(bootstrap_servers=os.getenv('KAFKA_BOOTSTRAP','localhost:9092'),value_serializer=lambda v:json.dumps(v).encode(),acks='all')
for i in range(100):
 p.send('clickstream',dict(schema_version=1,event_id=str(uuid.uuid4()),event_ts=datetime.now(timezone.utc).isoformat(),customer_id=f'C{i%50}',event_type=['view','cart','purchase'][i%3])).get(timeout=15)
p.close()
