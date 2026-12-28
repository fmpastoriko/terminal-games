create table dim_product as select product_id, product_name, category_name, department_name from product left join category using (category_id) left join department using (department_id);
