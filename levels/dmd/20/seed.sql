create table department as
select * from (values (1, 'Kitchen'), (2, 'Garden'), (3, 'Office')) as t(department_id, department_name);
create table category as
select * from (values (1, 'Tools', 1), (2, 'Tools', 2), (3, 'Pots', 1), (4, 'Paper', 3), (5, 'Seeds', 2)) as t(category_id, category_name, department_id);
create table product as
select * from (values
  (1, 'Whisk', 1), (2, 'Rake', 2), (3, 'Saucepan', 3), (4, 'Notebook', 4), (5, 'Basil', 5),
  (6, 'Gift Card', null), (7, 'Spatula', 1), (8, 'Trowel', 2), (9, 'Envelope', 4), (10, 'Voucher', null)
) as t(product_id, product_name, category_id);
