import json,time
from pathlib import Path
from prometheus_client import Gauge,start_http_server
fresh=Gauge('neoretail_freshness_seconds','Age de la publication')
errors=Gauge('neoretail_quality_failures','Nombre de règles en échec')
latency=Gauge('neoretail_pipeline_seconds','Durée du dernier pipeline')
start_http_server(9108)
while True:
    p=Path('data/catalog.json'); fresh.set(time.time()-p.stat().st_mtime if p.exists() else 1e9)
    q=Path('data/ge_results.json'); errors.set(sum(not x['success'] for x in json.loads(q.read_text())) if q.exists() else 1)
    r=Path('data/pipeline_seconds.txt'); latency.set(float(r.read_text()) if r.exists() else 0)
    time.sleep(10)
