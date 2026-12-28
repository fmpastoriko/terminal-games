create table dim_customer as
select distinct 'a-' || customer_id as customer_key, 'shop_a' as source_system, customer_id as source_customer_id, customer_name from shop_a_orders
union all
select distinct 'b-' || customer_id, 'shop_b', customer_id, customer_name from shop_b_orders;
create table fct_order as
select 'shop_a' as source_system, order_id, 'a-' || customer_id as customer_key, amount from shop_a_orders
union all
select 'shop_b', order_id, 'b-' || customer_id, amount from shop_b_orders;
