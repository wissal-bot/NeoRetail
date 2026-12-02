import pandas as pd,json
from pathlib import Path
p=Path('data/staging/pos_sales.parquet'); d=pd.read_parquet(p)
checks={'unique_sale':bool(d.sale_id.is_unique),'non_null':bool(d.sale_id.notna().all()),'positive_quantity':bool((d.quantity>0).all()),'price':bool((d.unit_price>=0).all())}
Path('data/quality.json').write_text(json.dumps(checks,indent=2)); print(checks)
if not all(checks.values()): raise SystemExit(1)
