create table fct_order as select distinct order_id, order_date, customer_id, shipping_fee from sales_raw;
create table fct_order_line as select order_id, line_no, product_id, quantity, line_amount, shipping_fee from sales_raw;
