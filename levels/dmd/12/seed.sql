create table invoice as
select i as invoice_id, date '2026-02-01' + cast(i as integer) as invoice_date from range(1, 8) as t(i);
create table payment as
select i as payment_id, 1 + i % 5 as invoice_id, 20 + i * 5 as amount from range(1, 13) as t(i);
create table card_payment as
select payment_id, case when payment_id % 2 = 0 then 'visa' else 'mastercard' end as card_brand from payment where payment_id % 3 = 0;
create table bank as
select * from (values (1, 'North Bank'), (2, 'River Bank'), (3, 'Hill Bank')) as t(bank_id, bank_name);
create table transfer_payment as
select payment_id, 1 + payment_id % 2 as bank_id from payment where payment_id % 3 = 1;
