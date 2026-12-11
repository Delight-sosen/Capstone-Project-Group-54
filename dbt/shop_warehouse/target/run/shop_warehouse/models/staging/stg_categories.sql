
  create view "retail_dw"."analytics"."stg_categories__dbt_tmp"
    
    
  as (
    select
    category_id,
    category_name,
    description,
    created_at,
    updated_at
from "retail_dw"."staging"."categories"
  );