
  
    

  create  table "retail_dw"."analytics"."dim_date__dbt_tmp"
  
  
    as
  
  (
    with date_spine as (
    select distinct
        cast(order_date as date) as date_day
    from "retail_dw"."analytics"."stg_orders"
    where order_date is not null

    union

    select distinct
        cast(signup_date as date) as date_day
    from "retail_dw"."analytics"."stg_customers"
    where signup_date is not null
)
select
    to_char(date_day, 'YYYYMMDD')::integer as date_key,
    date_day as date,
    extract(year from date_day)::text as year,
    extract(quarter from date_day)::text as quarter,
    to_char(date_day, 'Month') as month_name,
    extract(month from date_day)::integer as month,
    extract(day from date_day)::integer as day,
    to_char(date_day, 'Day') as day_of_week
from date_spine
where date_day is not null
order by date_day
  );
  