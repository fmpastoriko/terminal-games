create table orders_raw as
select i as order_id,
  date '2026-01-28' + cast(i * 2 + (i // 4) * 5 as integer) as order_date,
  date '2026-01-28' + cast(i * 2 + (i // 4) * 5 + 1 + i % 5 as integer) as ship_date,
  10 + (i * 13) % 40 as amount
from range(1, 16) as t(i);
