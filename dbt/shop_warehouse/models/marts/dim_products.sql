select
    {{ dbt_utils.generate_surrogate_key(['product_id']) }} as product_key,
    p.product_id,
    p.sku,
    p.product_name,
    c.category_name,
    c.description as category_description,
    p.unit_price,
    p.cost_price,
    p.is_active
from {{ ref('stg_products') }} p
left join {{ ref('stg_categories') }} c on p.category_id = c.category_id
