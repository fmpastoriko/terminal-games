create table fct_sale as
select i as sale_id, date '2026-01-03' + cast(i * 4 as integer) as sale_date, 1 + i % 3 as store_id, 20 + (i * 23) % 70 as amount
from range(1, 21) as t(i);
create table fct_target as
select * from (values (date '2026-01-01', 1, 90), (date '2026-01-01', 2, 80), (date '2026-02-01', 1, 120), (date '2026-02-01', 2, 100), (date '2026-02-01', 3, 60), (date '2026-03-01', 1, 110), (date '2026-03-01', 3, 70), (date '2026-04-01', 2, 95)) as t(month, store_id, target);
