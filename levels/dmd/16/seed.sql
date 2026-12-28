create table dim_customer as
select * from (values
  (1, 501, 'Lisbon', date '2026-01-01', date '2026-02-11'), (2, 501, 'Braga', date '2026-02-11', date '9999-12-31'),
  (3, 502, 'Porto', date '2026-01-01', date '9999-12-31'),
  (4, 503, 'Faro', date '2026-01-01', date '2026-02-01'), (5, 503, 'Tavira', date '2026-02-01', date '2026-03-10'), (6, 503, 'Faro', date '2026-03-10', date '9999-12-31')
) as t(customer_key, customer_id, city, valid_from, valid_to);
create table orders_raw as
select * from (values
  (1, 501, date '2026-01-15', 40), (2, 501, date '2026-02-10', 25), (3, 501, date '2026-02-11', 60), (4, 501, date '2026-03-20', 35),
  (5, 502, date '2026-01-02', 80), (6, 502, date '2026-03-31', 15),
  (7, 503, date '2026-01-31', 55), (8, 503, date '2026-02-01', 70), (9, 503, date '2026-03-09', 20), (10, 503, date '2026-03-10', 90), (11, 503, date '2026-04-02', 45)
) as t(order_id, customer_id, order_date, amount);
