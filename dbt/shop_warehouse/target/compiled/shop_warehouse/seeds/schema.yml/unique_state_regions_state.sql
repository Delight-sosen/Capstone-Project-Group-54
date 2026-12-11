
    
    

select
    state as unique_field,
    count(*) as n_records

from "retail_dw"."analytics"."state_regions"
where state is not null
group by state
having count(*) > 1


