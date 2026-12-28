create table customers_load as
select * from (values
  ('C1', 'Rosa Klein', 'Lisbon', date '2026-01-01'), ('C2', 'Sam Okoro', 'Porto', date '2026-01-01'),
  ('C1', 'Rosa Klein', 'Lisbon', date '2026-01-02'), ('C2', 'Sam Okoro', 'Faro', date '2026-01-02'), ('C3', 'Ivy Chen', 'Braga', date '2026-01-02'),
  ('C1', 'Rosa Klein', 'Evora', date '2026-01-03'), ('C2', 'Sam Okoro', 'Porto', date '2026-01-03'), ('C3', 'Ivy Chen', 'Braga', date '2026-01-03')
) as t(customer_no, customer_name, city, load_date);
create table orders_load as
select * from (values
  ('A10', 'C1', date '2026-01-01'), ('A10', 'C1', date '2026-01-02'), ('A11', 'C2', date '2026-01-02'), ('A12', 'C1', date '2026-01-03'), ('A13', 'C3', date '2026-01-03'), ('A11', 'C2', date '2026-01-03')
) as t(order_no, customer_no, load_date);
