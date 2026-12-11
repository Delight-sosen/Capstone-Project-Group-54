select
    product_id,
    category_id,
    sku,
    product_name,
    unit_price,
    cost_price,
    is_active,
    created_at,
    updated_at
from "retail_dw"."staging"."products"