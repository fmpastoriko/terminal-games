create table fct_order as select o.order_id, d.customer_key, o.order_date, o.amount from orders_raw o join dim_customer d on d.customer_id = o.customer_id and d.valid_to = date '9999-12-31';
