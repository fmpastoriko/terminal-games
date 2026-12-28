create table sales_vs_target as
with sales as (
  select cast(date_trunc('month', sale_date) as date) as month, store_id, sum(amount) as sales
  from fct_sale
  group by all
)
select month, store_id, coalesce(sales, 0) as sales, coalesce(target, 0) as target
from sales
full join fct_target using (month, store_id);
