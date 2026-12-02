import json
from pathlib import Path
import duckdb
import pandas as pd
import great_expectations as gx

def main():
    root=Path('data/ge'); root.mkdir(parents=True,exist_ok=True)
    context=gx.get_context(mode='file',project_root_dir=str(root.resolve()))
    results=[]
    frames={p.stem:pd.read_parquet(p) for p in Path('data/staging').glob('*.parquet')}
    with duckdb.connect('data/neoretail.duckdb',read_only=True) as c:
        for (name,) in c.execute("select table_name from information_schema.tables where table_schema='main'").fetchall():
            if name.startswith(('stg_','int_','dim_','fct_','gold_')): frames[name]=c.table(name).df()
    for name,frame in frames.items():
        source=context.data_sources.add_or_update_pandas(name='source_'+name)
        asset=source.add_dataframe_asset(name='asset') if not source.assets else source.assets[0]
        batchdef=asset.add_batch_definition_whole_dataframe('all') if not asset.batch_definitions else asset.batch_definitions[0]
        rules=[gx.expectations.ExpectTableRowCountToBeBetween(min_value=1)]
        for col in ['sale_id','product_id','customer_id','store_id','day','event_id']:
            if col in frame: rules.append(gx.expectations.ExpectColumnValuesToNotBeNull(column=col))
        for col in ['quantity','qty_on_hand','unit_price','forecast']:
            if col in frame: rules.append(gx.expectations.ExpectColumnValuesToBeBetween(column=col,min_value=0))
        suite=gx.ExpectationSuite(name='suite_'+name,expectations=rules)
        suite=context.suites.add_or_update(suite)
        definition=gx.ValidationDefinition(name='validate_'+name,data=batchdef,suite=suite)
        definition=context.validation_definitions.add_or_update(definition)
        result=definition.run(batch_parameters={'dataframe':frame})
        for r in result.results: results.append({'table':name,'rule':r.expectation_config.type,'success':bool(r.success)})
    context.build_data_docs()
    Path('data/ge_results.json').write_text(json.dumps(results,indent=2))
    if not results or not all(r['success'] for r in results): raise SystemExit(1)
if __name__=='__main__': main()
