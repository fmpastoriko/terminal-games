create table posts_raw as
select * from (values
  (1, 'Reading query plans', 'sql, performance'),
  (2, 'Window functions', 'sql'),
  (3, 'Packaging a tool', 'python, tooling'),
  (4, 'Holiday notes', null),
  (5, 'Faster imports', 'python,performance ,tooling'),
  (6, 'Naming things', 'style, style'),
  (7, 'Testing pipelines', 'python, sql, testing'),
  (8, 'A year of logs', 'performance, tooling'),
  (9, 'Small functions', 'style, python'),
  (10, 'Fake data', 'testing, sql, python')
) as t(post_id, title, tags);
