create table dim_product as
select p.product_id, p.product_name, coalesce(c.category_name, 'None') as category_name, coalesce(d.department_name, 'None') as department_name
from product p
left join category c on c.category_id = p.category_id
left join department d on d.department_id = c.department_id;
