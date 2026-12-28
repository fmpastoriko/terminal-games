create table dim_store as
select row_number() over (order by store_id) as store_key, store_id, store_name from stores
union all
select 0, null, 'Unknown';
create table fct_sale as
select r.sale_id, coalesce(d.store_key, 0) as store_key, r.amount
from sales_raw r
left join dim_store d on d.store_id = r.store_id;
