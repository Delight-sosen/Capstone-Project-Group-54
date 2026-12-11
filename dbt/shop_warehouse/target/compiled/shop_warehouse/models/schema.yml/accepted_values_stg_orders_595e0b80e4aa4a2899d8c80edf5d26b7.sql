
    
    

with all_values as (

    select
        status as value_field,
        count(*) as n_records

    from "retail_dw"."analytics"."stg_orders"
    group by status

)

select *
from all_values
where value_field not in (
    'COMPLETE','Completed','completed','shipped','cancelled','refunded','pending','processing'
)


