create table shop_export as
with orders as (
  select i as order_id, date '2026-01-04' + cast(i * 3 as integer) as order_date,
    case when i % 8 = 0 then null else 'C' || (1 + i % 5) end as customer_no, 4 + i % 3 as shipping_fee
  from range(1, 31) as t(i)
),
city as (
  select *, case
    when customer_no is null then null
    when customer_no = 'C1' then case when order_date < date '2026-02-01' then 'Lisbon' when order_date < date '2026-03-10' then 'Porto' else 'Lisbon' end
    when customer_no = 'C2' then case when order_date < date '2026-02-20' then 'Faro' else 'Braga' end
    when customer_no = 'C3' then 'Evora'
    when customer_no = 'C4' then case when order_date < date '2026-03-01' then 'Porto' else 'Sintra' end
    else 'Lisbon' end as customer_city
  from orders
),
line as (select order_id, n as line_no, 1 + (order_id * 2 + n) % 6 as p, 1 + (order_id + n) % 3 as quantity from orders cross join range(1, 5) as l(n) where n <= 1 + order_id % 4)
select c.order_id, c.order_date, c.customer_no, c.customer_city, l.line_no, 'P' || l.p as product_code,
  case l.p when 1 then 'Mug' when 2 then case when c.order_date < date '2026-02-15' then 'Tea Pot' else 'Teapot' end when 3 then 'Tray' when 4 then 'Kettle' when 5 then case when c.order_date < date '2026-03-05' then 'Spoon' else 'Tea Spoon' end else 'Cup' end as product_name,
  l.quantity, 3 + l.p * 2 as unit_price, c.shipping_fee
from line l join city c using (order_id)
order by c.order_id, l.line_no;
