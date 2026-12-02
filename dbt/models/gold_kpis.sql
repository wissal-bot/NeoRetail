select (select sum(revenue) from {{ ref('gold_daily') }}) as revenue,
(select sum(units) from {{ ref('gold_daily') }}) as units,
(select sum(sales) from {{ ref('gold_daily') }}) as sales,
(select sum(purchases)::double/nullif(sum(events),0) from {{ ref('fct_web_sessions') }}) as purchase_event_ratio,
(select avg(case when qty_on_hand=0 then 1.0 else 0.0 end) from {{ ref('fct_stock') }}) as stockout_ratio
