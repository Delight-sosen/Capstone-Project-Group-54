
  create view "retail_dw"."analytics"."stg_addresses__dbt_tmp"
    
    
  as (
    select
    address_id,
    customer_id,
    address_type,
    address_line,
    city,
    state,
    country,
    postal_code,
    coalesce(is_primary, false) as is_primary,
    created_at,
    updated_at
from "retail_dw"."staging"."addresses"
  );