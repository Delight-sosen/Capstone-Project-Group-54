select
    category_id,
    category_name,
    description,
    created_at,
    updated_at
from {{ source('staging', 'categories') }}
