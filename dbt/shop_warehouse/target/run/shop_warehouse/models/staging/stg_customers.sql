
  create view "retail_dw"."analytics"."stg_customers__dbt_tmp"
    
    
  as (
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
from "retail_dw"."staging"."customers"
  );