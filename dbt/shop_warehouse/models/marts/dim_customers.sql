select
    {{ dbt_utils.generate_surrogate_key(['customer_id']) }} as customer_key,
    customer_id,
    full_name,
    email,
    phone,
    signup_date,
    is_active
from {{ ref('stg_customers') }}
