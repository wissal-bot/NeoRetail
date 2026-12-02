select cast(snapshot_date as date) as day, store_id, product_id, qty_on_hand from read_csv_auto('../data/raw/stock/stock_snapshots.csv.gz')
