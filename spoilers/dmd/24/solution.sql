create table fct_account_month as
with months as (
  select account_id, last_day(cast(unnest(generate_series(date_trunc('month', first_day), date '2026-06-01', interval 1 month)) as date)) as month_end
  from (select account_id, min(tx_date) as first_day from transactions group by account_id)
)
select m.account_id, m.month_end, sum(t.amount) as balance
from months m
join transactions t on t.account_id = m.account_id and t.tx_date <= m.month_end
group by m.account_id, m.month_end;
