from pathlib import Path
import secrets,json
from cryptography.fernet import Fernet
p=Path(__file__).resolve().parents[1]/'infra'; env=p/'.env'
if not env.exists():
 vals=dict(POSTGRES_USER='neoretail',POSTGRES_PASSWORD=secrets.token_hex(16),POSTGRES_DB='airflow',MINIO_ROOT_USER='neoretail',MINIO_ROOT_PASSWORD=secrets.token_hex(16),AIRFLOW_UID='50000',AIRFLOW_FERNET_KEY=Fernet.generate_key().decode(),AIRFLOW_JWT_SECRET=secrets.token_hex(32),AIRFLOW_ADMIN_PASSWORD=secrets.token_hex(16))
 env.write_text(''.join(f'{k}={v}\n' for k,v in vals.items()))
else: vals=dict(line.split('=',1) for line in env.read_text(encoding='utf-8-sig').splitlines() if '=' in line and not line.startswith('#'))
f=p/'airflow-passwords.json'
if not f.exists(): f.write_text(json.dumps({'admin':vals['AIRFLOW_ADMIN_PASSWORD']}))

for key in ('BI_READER_PASSWORD','SUPERSET_SECRET_KEY','SUPERSET_ADMIN_PASSWORD','GRAFANA_PASSWORD'):
 if key not in vals:
  with env.open('a') as out: out.write('\n'+key+'='+secrets.token_hex(24)+'\n')
