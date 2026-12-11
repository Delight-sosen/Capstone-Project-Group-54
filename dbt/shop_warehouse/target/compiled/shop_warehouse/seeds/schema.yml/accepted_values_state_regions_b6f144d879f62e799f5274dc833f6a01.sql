
    
    

with all_values as (

    select
        region as value_field,
        count(*) as n_records

    from "retail_dw"."analytics"."state_regions"
    group by region

)

select *
from all_values
where value_field not in (
    'West','Northeast','South','Midwest'
)


