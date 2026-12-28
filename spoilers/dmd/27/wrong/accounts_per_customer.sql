create table bridge_account_owner as select account_id, customer_id, 1.0 / count(*) over (partition by customer_id) as weight from account_owner_raw;
