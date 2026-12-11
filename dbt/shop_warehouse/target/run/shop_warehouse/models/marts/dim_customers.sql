
  
    

  create  table "retail_dw"."analytics"."dim_customers__dbt_tmp"
  
  
    as
  
  (
    select
    md5(cast(coalesce(cast(customer_id as TEXT), '_dbt_utils_surrogate_key_null_') as TEXT)) as customer_key,
    customer_id,
    full_name,
    email,
    phone,
    signup_date,
    is_active
from "retail_dw"."analytics"."stg_customers"
  );
  