select
    order_id,
    customer_id,
    shipping_address_id,
    order_date,
    case
        when lower(trim(status)) = 'complete' then 'completed'
        else lower(trim(status))
    end as status,
    total_amount,
    created_at,
    updated_at
from {{ source('staging', 'orders') }}
