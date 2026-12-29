create table products_now as
select product_id, product_name, price, updated_at from products_copy
union
select product_id, product_name, price, updated_at from product_log where op <> 'd';
