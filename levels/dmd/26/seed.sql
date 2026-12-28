create table employee as
select * from (values
  (1, 'Nora', null), (2, 'Emil', 1), (3, 'Yara', 1), (4, 'Jonas', 2), (5, 'Mina', 2), (6, 'Otto', 4),
  (7, 'Lucia', 6), (8, 'Pavel', 3), (9, 'Greta', 6), (10, 'Tariq', null), (11, 'Sofie', 10)
) as t(employee_id, employee_name, manager_id);
