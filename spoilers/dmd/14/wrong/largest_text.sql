create table dim_customer as select customer_id, max(customer_name) as customer_name, max(city) as city from customer_updates group by customer_id;
