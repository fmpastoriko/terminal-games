create table fct_order as select distinct order_id, order_date, customer_id, shipping_fee from sales_raw;
create table fct_order_line as select order_id, min(line_no) as line_no, product_id, any_value(line_amount) as line_amount from sales_raw group by order_id, product_id;
