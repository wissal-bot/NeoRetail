select *, quantity * unit_price as revenue from {{ ref('stg_pos_sales') }} where quantity > 0 and unit_price >= 0
