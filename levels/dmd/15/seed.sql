create table customer_updates as
select * from (values
  (1, 'Lisbon', date '2026-01-03'), (1, 'Lisbon', date '2026-01-20'), (1, 'Evora', date '2026-02-11'), (1, 'Braga', date '2026-03-01'),
  (2, 'Porto', date '2026-01-04'),
  (3, 'Faro', date '2026-01-09'), (3, 'Tavira', date '2026-02-14'), (3, 'Faro', date '2026-04-20'),
  (4, 'Lisbon', date '2026-02-02'), (4, 'Coimbra', date '2026-02-28'), (4, 'Coimbra', date '2026-03-30'),
  (5, 'Sintra', date '2026-03-15')
) as t(customer_id, city, updated_on);
