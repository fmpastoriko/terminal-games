create table stores as
select * from (values (11, 'Harbour'), (12, 'Station'), (13, 'Old Town'), (14, 'Airport')) as t(store_id, store_name);
create table sales_raw as
select i as sale_id, case when i % 7 = 0 then null when i % 9 = 0 then 99 else 11 + i % 3 end as store_id, 5 + (i * 11) % 45 as amount
from range(1, 31) as t(i);
