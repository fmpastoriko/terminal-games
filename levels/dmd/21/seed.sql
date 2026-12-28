create table dim_date as
select cast(strftime(d, '%Y%m%d') as integer) as date_key, cast(d as date) as full_date from (select unnest(generate_series(date '2026-05-01', date '2026-05-14', interval 1 day)) as d);
create table dim_store as
select * from (values (1, 'Harbour'), (2, 'Station'), (3, 'Old Town')) as t(store_key, store_name);
create table dim_product as
select * from (values (1, 'Whisk'), (2, 'Rake'), (3, 'Saucepan'), (4, 'Basil'), (5, 'Trowel')) as t(product_key, product_name);
create table dim_customer as
select * from (values (1, 'Rosa Klein'), (2, 'Sam Okoro'), (3, 'Ivy Chen'), (4, 'Max Weber')) as t(customer_key, customer_name);
create table fct_sale as
select i as sale_id, 20260501 + (i * 3) % 11 as date_key, 1 + i % 3 as store_key, 1 + i % 4 as product_key,
  case when i % 5 = 0 then null else 1 + i % 4 end as customer_key, 5 + (i * 7) % 30 as amount
from range(1, 25) as t(i);
