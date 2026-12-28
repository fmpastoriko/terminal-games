Goal
  order_events has one row per event. Some parcels were shipped twice.
  Build fct_order_progress with one row per order that fills up over time:
    order_id, ordered_on, paid_on, shipped_on, delivered_on,
    days_to_deliver
  Take the first date when an event happened twice. A step that has not
  happened yet stays null. days_to_deliver counts the days from ordered_on
  to delivered_on.

Terms you may need
  accumulating snapshot fact table, milestone, lag measure, pivot

Reading
  The Data Warehouse Toolkit, 3rd edition, chapter 4
