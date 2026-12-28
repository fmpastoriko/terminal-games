create table city as select distinct customer_city, customer_province from orders_raw;
create table customer as select distinct customer_id, customer_name, customer_city from orders_raw;
create table product as select product_id, product_name, product_category, max(unit_price) as unit_price from orders_raw group by all;
create table orders as select distinct order_id, order_date, customer_id from orders_raw;
create table order_line as select order_id, line_no, product_id, quantity from orders_raw;
