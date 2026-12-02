select s.*, p.category from {{ ref('int_sales') }} s join {{ ref('dim_products') }} p using(product_id)
