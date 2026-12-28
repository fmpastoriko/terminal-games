create table dim_customer as
with changes as (
  select *, lag(city) over (partition by customer_id order by updated_on) as before from customer_updates
),
periods as (
  select customer_id, city, updated_on as valid_from,
    coalesce(lead(updated_on) over (partition by customer_id order by updated_on), date '9999-12-31') as valid_to
  from changes
  where city is distinct from before
)
select row_number() over (order by customer_id, valid_from) as customer_key, *, valid_to = date '9999-12-31' as is_current
from periods;
