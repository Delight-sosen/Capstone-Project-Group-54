select
    order_item_id,
    order_id,
    product_id,
    quantity,
    unit_price,
    discount_pct,
    created_at,
    updated_at
from "retail_dw"."staging"."order_items"