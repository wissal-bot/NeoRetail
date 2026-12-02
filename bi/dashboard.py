import duckdb,streamlit as st
st.title('NeoRetail — ventes')
with duckdb.connect('data/neoretail.duckdb',read_only=True) as c: d=c.sql('select * from gold_daily order by day').df()
a,b,c=st.columns(3); a.metric('CA',f'{d.revenue.sum():,.2f} €'); b.metric('Unités',int(d.units.sum())); c.metric('Ventes',int(d.sales.sum())); st.line_chart(d.set_index('day')[['revenue']]); st.line_chart(d.set_index('day')[['units']])
