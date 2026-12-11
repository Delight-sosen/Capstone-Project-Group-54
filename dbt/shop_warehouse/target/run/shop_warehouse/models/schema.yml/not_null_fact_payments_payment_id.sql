
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select payment_id
from "retail_dw"."analytics"."fact_payments"
where payment_id is null



  
  
      
    ) dbt_internal_test