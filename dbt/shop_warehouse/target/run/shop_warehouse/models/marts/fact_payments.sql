
  
    

  create  table "retail_dw"."analytics"."fact_payments__dbt_tmp"
  
  
    as
  
  (
    select
    p.payment_id,
    p.order_id,
    coalesce(dc.customer_key, 'Missing') as customer_key,
    coalesce(to_char(p.paid_at, 'YYYYMMDD')::integer, 19700101) as date_key,
    p.payment_method,
    p.payment_status,
    p.amount,
    p.updated_at
from "retail_dw"."analytics"."stg_payments" p
left join "retail_dw"."analytics"."stg_orders" o on p.order_id = o.order_id
left join "retail_dw"."analytics"."dim_customers" dc on o.customer_id = dc.customer_id
  );
  