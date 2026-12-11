
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select state
from "retail_dw"."analytics"."state_regions"
where state is null



  
  
      
    ) dbt_internal_test