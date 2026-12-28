Goal
  employee points to itself: manager_id is the employee_id of the boss, and
  nobody knows how many levels there are.
  Build employee_tree, so that one plain join finds everyone below a boss:
    boss_id, employee_id, levels_down
  It has one row for each employee with every boss above them, however far
  up, and one row for each employee with themselves at levels_down 0.

Terms you may need
  recursive relationship, ragged hierarchy, closure table, bridge table,
  recursive common table expression

Reading
  The Data Warehouse Toolkit, 3rd edition, chapter 7
