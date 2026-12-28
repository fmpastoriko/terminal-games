create table shop_a_orders as
select i as order_id, 1 + (i * 3) % 7 as customer_id, 'Customer A' || (1 + (i * 3) % 7) as customer_name, 20 + (i * 7) % 50 as amount
from range(1, 25) as t(i);
create table shop_b_orders as
select i as order_id, 1 + (i * 2) % 5 as customer_id, 'Customer B' || (1 + (i * 2) % 5) as customer_name, 15 + (i * 11) % 60 as amount
from range(1, 19) as t(i);
