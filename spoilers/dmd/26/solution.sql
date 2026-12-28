create table employee_tree as
with recursive tree(boss_id, employee_id, levels_down) as (
  select employee_id, employee_id, 0 from employee
  union all
  select t.boss_id, e.employee_id, t.levels_down + 1
  from tree t
  join employee e on e.manager_id = t.employee_id
)
select * from tree;
