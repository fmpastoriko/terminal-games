create table customer_updates as
select * from (values
  (1, 'Rosa Klein', 'Lisbon', timestamp '2026-01-03 09:00:00'),
  (2, 'Sam Okoro', 'Porto', timestamp '2026-01-04 10:00:00'),
  (1, 'Rosa Klein', 'Braga', timestamp '2026-03-01 08:30:00'),
  (3, 'Ivy Chen', 'Faro', timestamp '2026-01-09 12:00:00'),
  (1, 'Rosa Klein', 'Evora', timestamp '2026-02-11 17:45:00'),
  (2, 'Sam Okoro', 'Porto', timestamp '2026-01-04 10:00:00'),
  (4, 'Max Weber', 'Lisbon', timestamp '2026-02-02 11:00:00'),
  (3, 'Ivy Chen-Hall', 'Faro', timestamp '2026-04-20 15:10:00'),
  (4, 'Max Weber', 'Coimbra', timestamp '2026-02-28 11:00:00'),
  (4, 'Max Weber', 'Coimbra', timestamp '2026-02-28 11:00:00'),
  (5, 'Zoe Adler', 'Sintra', timestamp '2026-03-15 13:20:00')
) as t(customer_id, customer_name, city, updated_at);
