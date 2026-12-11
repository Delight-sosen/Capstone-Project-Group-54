
  
    

  create  table "retail_dw"."analytics"."dim_geography__dbt_tmp"
  
  
    as
  
  (
    select
    md5(cast(coalesce(cast(address_id as TEXT), '_dbt_utils_surrogate_key_null_') as TEXT)) as geography_key,
    a.address_id,
    a.city,
    a.state,
    coalesce(s.region, 'Unknown') as region,
    a.country
from "retail_dw"."analytics"."stg_addresses" a
left join "retail_dw"."analytics"."state_regions" s on a.state = s.state
  );
  