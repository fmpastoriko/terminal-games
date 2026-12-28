create table dim_order_flags as
select row_number() over (order by is_gift, is_express, payment_type) as flags_key, *
from (select distinct is_gift, is_express, payment_type from orders_raw);
create table fct_order as select o.order_id, f.flags_key, o.amount from orders_raw o join dim_order_flags f using (is_gift, is_express, payment_type);
