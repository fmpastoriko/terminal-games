create table city as select distinct customer_city, customer_province from orders_raw;
create table customer as select min(customer_id) as customer_id, customer_name, min(customer_city) as customer_city from orders_raw group by customer_name;
create table product as select distinct product_id, product_name, product_category from orders_raw;
create table orders as select distinct order_id, order_date, customer_id from orders_raw;
create table order_line as select order_id, line_no, product_id, quantity, unit_price from orders_raw;
