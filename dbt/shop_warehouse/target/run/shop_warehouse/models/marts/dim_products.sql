
  
    

  create  table "retail_dw"."analytics"."dim_products__dbt_tmp"
  
  
    as
  
  (
    select
    md5(cast(coalesce(cast(product_id as TEXT), '_dbt_utils_surrogate_key_null_') as TEXT)) as product_key,
    p.product_id,
    p.sku,
    p.product_name,
    c.category_name,
    c.description as category_description,
    p.unit_price,
    p.cost_price,
    p.is_active
from "retail_dw"."analytics"."stg_products" p
left join "retail_dw"."analytics"."stg_categories" c on p.category_id = c.category_id
  );
  