create table fct_order_progress as
with steps as (
  select order_id,
    min(event_date) filter (event = 'ordered') as ordered_on,
    min(event_date) filter (event = 'paid') as paid_on,
    min(event_date) filter (event = 'shipped') as shipped_on,
    min(event_date) filter (event = 'delivered') as delivered_on
  from order_events
  group by order_id
)
select *, delivered_on - ordered_on as days_to_deliver from steps;
