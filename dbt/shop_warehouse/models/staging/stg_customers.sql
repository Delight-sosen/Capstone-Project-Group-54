select
    customer_id,
    first_name,
    last_name,
    trim(first_name || ' ' || last_name) as full_name,
    email,
    phone,
    signup_date,
    is_active,
    created_at,
    updated_at
from {{ source('staging', 'customers') }}
