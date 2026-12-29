create table products_copy as
select * from (values
  (1, 'Desk Lamp', 35, timestamp '2026-03-01 09:00:00'),
  (2, 'Office Chair', 120, timestamp '2026-03-01 09:00:00'),
  (3, 'Bookshelf', 80, timestamp '2026-02-11 14:30:00'),
  (4, 'Floor Mat', 25, timestamp '2026-01-20 10:15:00'),
  (5, 'Wall Clock', 18, timestamp '2026-02-25 16:00:00'),
  (6, 'Coat Rack', 40, timestamp '2026-01-08 08:45:00')
) as t(product_id, product_name, price, updated_at);
create table product_log as
select * from (values
  (101, 'u', 1, 'Desk Lamp', 39, timestamp '2026-03-02 10:00:00'),
  (105, 'u', 1, 'Desk Lamp LED', 39, timestamp '2026-03-03 08:00:00'),
  (102, 'c', 7, 'Side Table', 60, timestamp '2026-03-02 11:00:00'),
  (104, 'd', 3, null, null, null),
  (103, 'u', 2, 'Office Chair', 110, timestamp '2026-03-01 09:00:00'),
  (108, 'c', 5, 'Wall Clock', 21, timestamp '2026-03-04 09:00:00'),
  (105, 'u', 1, 'Desk Lamp LED', 39, timestamp '2026-03-03 08:00:00'),
  (111, 'u', 7, 'Side Table', 52, timestamp '2026-03-03 12:00:00'),
  (106, 'd', 5, null, null, null),
  (110, 'd', 8, null, null, null),
  (107, 'u', 7, 'Side Table', 55, timestamp '2026-03-03 12:00:00'),
  (104, 'd', 3, null, null, null),
  (109, 'c', 8, 'Plant Pot', 12, timestamp '2026-03-04 10:00:00')
) as t(log_pos, op, product_id, product_name, price, updated_at);
