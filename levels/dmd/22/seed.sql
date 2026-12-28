create table orders_raw as
select i as order_id, i % 4 = 0 as is_gift, i % 3 = 0 as is_express, case when i % 5 < 3 then 'card' else 'cash' end as payment_type, 12 + (i * 17) % 60 as amount
from range(1, 26) as t(i);
