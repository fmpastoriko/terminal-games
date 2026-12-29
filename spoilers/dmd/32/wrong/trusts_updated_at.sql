create table products_now as
select product_id, product_name, price, updated_at
from (select 0 as log_pos, 'c' as op, * from products_copy union all select * from product_log)
where product_id not in (select product_id from product_log group by product_id having arg_max(op, log_pos) = 'd') and op <> 'd'
qualify row_number() over (partition by product_id order by updated_at desc, log_pos) = 1;
