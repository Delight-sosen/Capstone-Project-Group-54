select
    {{ dbt_utils.generate_surrogate_key(['address_id']) }} as geography_key,
    a.address_id,
    a.city,
    a.state,
    coalesce(s.region, 'Unknown') as region,
    a.country
from {{ ref('stg_addresses') }} a
left join {{ ref('state_regions') }} s on a.state = s.state
