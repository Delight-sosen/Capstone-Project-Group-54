
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    

with child as (
    select geography_key as from_field
    from "retail_dw"."analytics"."fact_order_items"
    where geography_key is not null
),

parent as (
    select geography_key as to_field
    from "retail_dw"."analytics"."dim_geography"
)

select
    from_field

from child
left join parent
    on child.from_field = parent.to_field

where parent.to_field is null



  
  
      
    ) dbt_internal_test