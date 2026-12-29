create table products_now as
select product_id, product_name, price, updated_at
from (select * from product_log qualify row_number() over (partition by product_id order by log_pos desc) = 1)
where op <> 'd';
