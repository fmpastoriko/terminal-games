create table dim_customer as
select customer_id as customer_key, 'shop_a' as source_system, customer_id as source_customer_id, any_value(customer_name) as customer_name from shop_a_orders group by customer_id
union all
select customer_id, 'shop_b', customer_id, any_value(customer_name) from shop_b_orders group by customer_id;
create table fct_order as
select 'shop_a' as source_system, order_id, customer_id as customer_key, amount from shop_a_orders
union all
select 'shop_b', order_id, customer_id, amount from shop_b_orders;
