{{
    config(
        materialized='incremental',
        unique_key='order_item_id'
    )
}}

select
    oi.order_item_id,
    oi.order_id,
    coalesce(dc.customer_key, 'Missing') as customer_key,
    coalesce(dp.product_key, 'Missing') as product_key,
    coalesce(dg.geography_key, 'Missing') as geography_key,
    coalesce(to_char(o.order_date, 'YYYYMMDD')::integer, 19700101) as date_key,
    oi.quantity,
    oi.unit_price,
    oi.discount_pct,
    (oi.quantity * oi.unit_price * (1 - coalesce(oi.discount_pct, 0) / 100.0)) as line_total,
    (oi.quantity * (oi.unit_price - coalesce(dp.cost_price, 0)) * (1 - coalesce(oi.discount_pct, 0) / 100.0)) as gross_margin,
    oi.updated_at
from {{ ref('stg_order_items') }} oi
inner join {{ ref('stg_orders') }} o on oi.order_id = o.order_id
left join {{ ref('dim_customers') }} dc on o.customer_id = dc.customer_id
left join {{ ref('dim_products') }} dp on oi.product_id = dp.product_id
left join {{ ref('dim_geography') }} dg on o.shipping_address_id = dg.address_id

{% if is_incremental() %}
where oi.updated_at > (select max(updated_at) from {{ this }})
{% endif %}
