create table transactions as
select * from (values
  (1, date '2026-01-05', 500), (1, date '2026-01-31', -120), (1, date '2026-03-14', 200), (1, date '2026-06-30', -80),
  (2, date '2026-02-10', 1000), (2, date '2026-02-11', -250), (2, date '2026-05-02', -300),
  (3, date '2026-04-20', 75), (3, date '2026-04-21', 25),
  (4, date '2026-06-01', 640)
) as t(account_id, tx_date, amount);
