create table fct_account_month as select distinct account_id, last_day(tx_date) as month_end, sum(amount) over (partition by account_id order by last_day(tx_date)) as balance from transactions;
