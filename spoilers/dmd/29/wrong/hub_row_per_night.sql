create table hub_customer as select md5(customer_no) as customer_hk, customer_no, load_date from customers_load;
create table hub_order as select md5(order_no) as order_hk, order_no, min(load_date) as load_date from orders_load group by order_no;
create table link_order_customer as select md5(order_no) as order_hk, md5(customer_no) as customer_hk, min(load_date) as load_date from orders_load group by order_no, customer_no;
create table sat_customer as select md5(customer_no) as customer_hk, load_date, customer_name, city from (select *, lag(customer_name) over w as old_name, lag(city) over w as old_city from customers_load window w as (partition by customer_no order by load_date)) where customer_name is distinct from old_name or city is distinct from old_city;
