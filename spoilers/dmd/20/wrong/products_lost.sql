create table dim_product as select product_id, product_name, category_name, department_name from product join category using (category_id) join department using (department_id);
