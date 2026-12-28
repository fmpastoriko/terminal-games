create table employee_tree as select employee_id as boss_id, employee_id, 0 as levels_down from employee union all select manager_id, employee_id, 1 from employee where manager_id is not null;
