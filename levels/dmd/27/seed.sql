create table account as
select * from (values (1, 1200), (2, 300), (3, 900), (4, 2500), (5, 80)) as t(account_id, balance);
create table account_owner_raw as
select * from (values (1, 501), (1, 502), (2, 503), (3, 501), (3, 503), (3, 504), (4, 505), (5, 502), (5, 505)) as t(account_id, customer_id);
