"""Generate deterministic synthetic sources; never overwrite existing files."""
import argparse
import gzip
import json
import random
from pathlib import Path
import pandas as pd


def generate(root):
    root = Path(root)
    r = random.Random(42)
    def save(path, rows):
        p = root / path
        p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists():
            pd.DataFrame(rows).to_csv(p, index=False, compression='gzip')
    def jsonl(path, rows):
        p = root / path
        p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists():
            with gzip.open(p, 'wt', encoding='utf-8') as f:
                for row in rows:
                    f.write(json.dumps(row) + '\n')
    customers = [dict(customer_id=f'C{i}', customer_key=i+1, region='IDF', segment='Standard', email_pseudo=f'u{i}@synthetic.invalid', phone_pseudo=f'pseudo{i}', signup_date='2025-01-01', consent_marketing=False, is_active=True) for i in range(50)]
    products = [dict(product_id=f'P{i}', product_key=i+1, sku=f'SKU-{i}', category='Grocery', subcategory='A', brand='Demo', list_price=10+i, unit_cost=5, vat_rate=.2, is_active=True, effective_from='2025-01-01', effective_to=None, is_current=True) for i in range(10)]
    stores = [dict(store_id=f'S{i}', store_key=i+1, city='Paris', format='super', is_active=True) for i in range(3)]
    sales, orders, items, returns, events = [], [], [], [], []
    for d, day in enumerate(pd.date_range('2025-05-01', periods=90)):
        ts = day.strftime('%Y-%m-%d')
        for i in range(20+r.randrange(15)):
            customer=f'C{r.randrange(50)}'; product=r.randrange(10); qty=r.randrange(1,5); price=10+product
            sales.append(dict(sale_id=f'V{d}-{i}', sale_ts=ts+' 10:00:00', customer_id=customer, product_id=f'P{product}', store_id=f'S{r.randrange(3)}', qty=qty, quantity=qty, unit_price=price, discount_rate=0., net_amount=qty*price))
        for i in range(8):
            oid=f'O{d}-{i}'; customer=f'C{r.randrange(50)}'; product=r.randrange(10); price=10+product
            orders.append(dict(order_id=oid, order_ts=ts+' 12:00:00', customer_id=customer, channel='web', payment_method='card', status='paid', promo_code='NONE'))
            items.append(dict(order_item_id=len(items)+1, order_id=oid, product_id=f'P{product}', qty=2, unit_price=price, discount_rate=0., net_amount=2*price))
            if i==0:
                returns.append(dict(return_id=f'R{d}', order_id=oid, product_id=f'P{product}', return_qty=1, quantity=1, return_ts=ts+' 15:00:00', reason='other', return_amount=price))
            events.append(dict(event_id=f'E{d}-{i}', event_ts=ts+'T11:00:00', session_id=f'SESS{d}-{i}', customer_id=customer, event_type='product_view', product_id=f'P{product}', device='desktop', source='direct', latency_ms=100))
    for name, rows in [('customers',customers),('products',products),('stores',stores),('returns',returns)]:
        save(f'raw/{name}/{name}.csv.gz',rows)
        save(f'data/raw/{name}/{name}.csv.gz',rows)
    save('raw/pos/pos_sales.csv.gz',sales)
    save('data/raw/pos_sales/pos_sales.csv.gz',sales)
    for name, rows in [('orders',orders),('order_items',items)]:
        save(f'raw/orders/{name}.csv.gz',rows)
        save(f'data/raw/{name}/{name}.csv.gz',rows)
    gl=[dict(entry_id='GL1',posting_date='2025-01-01',account_code=707000,cost_center='CC1',document_type='SALE',amount=100.,currency='EUR')]
    save('raw/erp/gl_entries.csv.gz',gl)
    save('data/raw/gl_entries/gl_entries.csv.gz',gl)
    jsonl('cdc/customer_updates.jsonl.gz',[dict(op='U',customer_id='C0',change_ts='2025-06-15T12:00:00',new_region='IDF',new_segment='Premium',new_consent_marketing=False)])
    jsonl('stream/clickstream.jsonl.gz',events)

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    generate(parser.parse_args().root)
    print('Sources synthétiques disponibles (raw, data/raw, cdc, stream).')
