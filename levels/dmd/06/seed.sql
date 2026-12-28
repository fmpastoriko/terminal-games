create table sales_raw as
with orders as (
  select i as order_id, date '2026-04-01' + cast(i as integer) as order_date, 1 + i % 6 as customer_id, 10 + 5 * (i % 3) as shipping_fee
  from range(1, 21) as t(i)
),
line as (
  select order_id, n as line_no, 1 + (order_id + n // 3) % 5 as product_id, 1 + n % 2 as quantity
  from orders cross join range(1, 5) as l(n)
  where n <= 1 + order_id % 4
)
select
  o.order_id, o.order_date, o.customer_id, l.line_no, cast(l.product_id as integer) as product_id,
  l.quantity, cast(l.product_id as integer) * 10 * l.quantity as line_amount, o.shipping_fee
from line l join orders o using (order_id)
order by o.order_id, l.line_no;
