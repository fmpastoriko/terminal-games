create table city as
select * from (values ('Bandung', 'West Java'), ('Surabaya', 'East Java'), ('Medan', 'North Sumatra'), ('Makassar', 'South Sulawesi')) as t(customer_city, customer_province);
create table customer as
select * from (values (1, 'Rina Hartono', 'Bandung'), (2, 'Tom Baker', 'Surabaya'), (3, 'Mei Tan', 'Medan'), (4, 'Joko Salim', 'Bandung'), (5, 'Lia Kurnia', 'Surabaya')) as t(customer_id, customer_name, customer_city);
create table product as
select * from (values (1, 'Notebook', 'Paper'), (2, 'Gel Pen', 'Writing'), (3, 'Desk Lamp', 'Desk'), (4, 'Page Marker', 'Paper')) as t(product_id, product_name, product_category);
create table orders as
select i as order_id, date '2026-03-01' + cast(i as integer) as order_date, case when i % 5 = 0 then null else 1 + i % 4 end as customer_id
from range(1, 13) as t(i);
create table order_line as
select order_id, n as line_no, 1 + (order_id + n) % 3 as product_id, 1 + order_id % 2 as quantity, 5 + n * 2 as unit_price
from orders cross join range(1, 4) as l(n)
where n <= 1 + order_id % 3;
