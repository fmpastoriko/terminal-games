create table order_events as
select * from (values
  (1, 'ordered', date '2026-03-01'), (1, 'paid', date '2026-03-02'), (1, 'shipped', date '2026-03-04'), (1, 'delivered', date '2026-03-07'),
  (2, 'ordered', date '2026-03-02'), (2, 'paid', date '2026-03-02'), (2, 'shipped', date '2026-03-05'),
  (3, 'ordered', date '2026-03-03'),
  (4, 'ordered', date '2026-03-03'), (4, 'paid', date '2026-03-06'), (4, 'shipped', date '2026-03-08'), (4, 'shipped', date '2026-03-15'), (4, 'delivered', date '2026-03-18'),
  (5, 'ordered', date '2026-03-04'), (5, 'paid', date '2026-03-05'),
  (6, 'ordered', date '2026-03-05'), (6, 'paid', date '2026-03-05'), (6, 'shipped', date '2026-03-06'), (6, 'delivered', date '2026-03-06')
) as t(order_id, event, event_date);
