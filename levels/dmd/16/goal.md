Goal
  dim_customer already has one row per period in which a customer lived in
  one city. valid_to is the day the next period starts.
  Build fct_order from orders_raw:
    order_id, customer_key, order_date, amount
  customer_key must point to the row that was valid on the day of the order,
  so that old orders stay with the old city.

Terms you may need
  type 2, point-in-time join, surrogate key lookup, half-open interval

Reading
  The Data Warehouse Toolkit, 3rd edition, chapter 5
