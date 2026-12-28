create table orders_raw as
with customer(customer_id, customer_name, customer_city) as (
  values
    (1, 'Rina Hartono', 'Bandung'), (2, 'Tom Baker', 'Surabaya'),
    (3, 'Mei Tan', 'Medan'), (4, 'Rina Hartono', 'Malang'),
    (5, 'Ana Wijaya', 'Bandung'), (6, 'Joko Salim', 'Bogor'),
    (7, 'Lia Kurnia', 'Surabaya'), (8, 'Ben Carter', 'Medan')
),
city(customer_city, customer_province) as (
  values
    ('Bandung', 'West Java'), ('Bogor', 'West Java'), ('Surabaya', 'East Java'),
    ('Malang', 'East Java'), ('Medan', 'North Sumatra')
),
product(product_id, product_name, product_category, base_price) as (
  values
    (1, 'Notebook', 'Paper', 12), (2, 'Sketchbook', 'Paper', 30),
    (3, 'Gel Pen', 'Writing', 5), (4, 'Brush Pen', 'Writing', 9),
    (5, 'Ink Bottle', 'Writing', 18), (6, 'Desk Lamp', 'Desk', 80),
    (7, 'Book Stand', 'Desk', 45), (8, 'Page Marker', 'Paper', 4)
),
orders as (
  select i as order_id, date '2026-01-02' + cast(i * 3 as integer) as order_date, 1 + (i * 5) % 8 as customer_id
  from range(1, 31) as t(i)
),
line as (
  select order_id, n as line_no, 1 + (order_id * 3 + n) % 8 as product_id, 1 + (order_id + n) % 4 as quantity
  from orders cross join range(1, 5) as l(n)
  where n <= 1 + order_id % 4
)
select
  o.order_id, o.order_date, c.customer_id, c.customer_name, c.customer_city, t.customer_province,
  l.line_no, p.product_id, p.product_name, p.product_category, l.quantity,
  p.base_price + case when o.order_date >= date '2026-02-15' then 2 else 0 end as unit_price
from line l
join orders o using (order_id)
join customer c using (customer_id)
join city t using (customer_city)
join product p using (product_id)
order by o.order_id, l.line_no;
