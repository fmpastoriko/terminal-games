create table lessons_raw as
select * from (values
  ('Ada', 'Maths', 'Mr Finch'), ('Ada', 'Music', 'Ms Lark'), ('Ada', 'Art', 'Ms Wren'),
  ('Ben', 'Maths', 'Ms Crane'), ('Ben', 'Music', 'Ms Lark'),
  ('Cleo', 'Maths', 'Mr Finch'), ('Cleo', 'Art', 'Mr Heron'),
  ('Dan', 'Music', 'Mr Swift'), ('Dan', 'Maths', 'Ms Crane'), ('Dan', 'Art', 'Ms Wren'),
  ('Eva', 'Music', 'Mr Swift'), ('Eva', 'Maths', 'Mr Finch')
) as t(student, subject, teacher);
