create table dim_date as
with days as (
  select cast(unnest(generate_series((select min(order_date) from orders_raw), (select max(ship_date) from orders_raw), interval 1 day)) as date) as full_date
)
select cast(strftime(full_date, '%Y%m%d') as integer) as date_key, full_date, year(full_date) as year, month(full_date) as month, isodow(full_date) >= 6 as is_weekend
from days;
create table fct_order as
select order_id, cast(strftime(order_date, '%Y%m%d') as integer) as order_date_key, cast(strftime(ship_date, '%Y%m%d') as integer) as ship_date_key, amount
from orders_raw;
