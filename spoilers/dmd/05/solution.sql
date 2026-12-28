create table dim_customer as
with source as (
  select distinct 'shop_a' as source_system, customer_id as source_customer_id, customer_name from shop_a_orders
  union all
  select distinct 'shop_b', customer_id, customer_name from shop_b_orders
)
select row_number() over (order by source_system, source_customer_id) as customer_key, * from source;
create table fct_order as
with source as (
  select 'shop_a' as source_system, * from shop_a_orders
  union all
  select 'shop_b', * from shop_b_orders
)
select s.source_system, s.order_id, d.customer_key, s.amount
from source s
join dim_customer d on d.source_system = s.source_system and d.source_customer_id = s.customer_id;
