
  create view "retail_dw"."analytics"."stg_payments__dbt_tmp"
    
    
  as (
    select
    payment_id,
    order_id,
    payment_method,
    payment_status,
    amount,
    transaction_ref,
    paid_at,
    created_at,
    updated_at
from "retail_dw"."staging"."payments"
  );