import os, json
from pathlib import Path
import duckdb
import psycopg
from psycopg import sql

def main():
    with psycopg.connect(host='localhost', port=5432, dbname=os.environ['POSTGRES_DB'], user=os.environ['POSTGRES_USER'], password=os.environ['POSTGRES_PASSWORD']) as pg, duckdb.connect('data/neoretail.duckdb',read_only=True) as db:
        pg.execute('create schema if not exists neoretail_gold')
        pg.execute('create schema if not exists neoretail_catalog')
        pg.execute('create table if not exists neoretail_catalog.tables (zone text, name text, uri text, rows bigint, version integer, primary key(zone,name))')
        pg.execute('create table if not exists neoretail_catalog.audit (ts timestamptz default now(), actor text default current_user, action text)')
        for item in json.loads(Path('data/catalog.json').read_text()):
            pg.execute('insert into neoretail_catalog.tables values (%s,%s,%s,%s,%s) on conflict(zone,name) do update set uri=excluded.uri, rows=excluded.rows, version=excluded.version',(item['zone'],item['table'],f"s3://{item['zone']}/delta/{item['table']}",item['rows'],item['version']))
        for name in ['gold_daily','gold_forecast','gold_kpis','fct_stock','fct_web_sessions']:
            frame=db.table(name).df()
            types=[('double precision' if k.kind in 'fi' else 'boolean' if k.kind=='b' else 'text') for k in frame.dtypes]
            table=sql.Identifier('neoretail_gold',name)
            pg.execute(sql.SQL('drop table if exists {}').format(table))
            pg.execute(sql.SQL('create table {} ({})').format(table,sql.SQL(',').join(sql.SQL('{} {}').format(sql.Identifier(col),sql.SQL(t)) for col,t in zip(frame.columns,types))))
            with pg.cursor().copy(sql.SQL('copy {} from stdin').format(table)) as cp:
                for row in frame.itertuples(index=False,name=None):
                    cp.write_row(tuple(None if __import__('pandas').isna(v) else float(v) if t=='double precision' else bool(v) if t=='boolean' else str(v) for v,t in zip(row,types)))
        if not pg.execute("select 1 from pg_roles where rolname='neoretail_reader'").fetchone():
            pg.execute('create role neoretail_reader login')
        pg.execute(sql.SQL('alter role neoretail_reader password {}').format(sql.Literal(os.environ['BI_READER_PASSWORD'])))
        pg.execute('grant usage on schema neoretail_gold to neoretail_reader')
        pg.execute('grant select on all tables in schema neoretail_gold to neoretail_reader')
        pg.execute("insert into neoretail_catalog.audit(action) values ('publish_gold')")
        pg.commit()
if __name__=='__main__': main()
