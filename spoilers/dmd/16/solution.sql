create table fct_order as
select o.order_id, d.customer_key, o.order_date, o.amount
from orders_raw o
join dim_customer d on d.customer_id = o.customer_id and o.order_date >= d.valid_from and o.order_date < d.valid_to;
