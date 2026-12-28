create table bridge_account_owner as select account_id, customer_id, case when customer_id = min(customer_id) over (partition by account_id) then 1 else 0 end as weight from account_owner_raw;
