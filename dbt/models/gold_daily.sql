select cast(sale_ts as date) as day, sum(revenue) as revenue, sum(quantity) as units, count(*) as sales from {{ ref('fct_sales') }} group by 1
