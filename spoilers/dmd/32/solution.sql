create table products_now as
with every_row as (
  select 0 as log_pos, 'c' as op, * from products_copy
  union all
  select * from product_log
),
newest as (
  select * from every_row
  qualify row_number() over (partition by product_id order by log_pos desc) = 1
)
select product_id, product_name, price, updated_at from newest where op <> 'd';
