
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select geography_key
from "retail_dw"."analytics"."fact_order_items"
where geography_key is null



  
  
      
    ) dbt_internal_test