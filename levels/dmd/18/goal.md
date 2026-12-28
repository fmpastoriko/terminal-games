Goal
  orders_raw has an order date and a ship date.
  Build dim_date with one row for every day from the first order date to
  the last ship date, also for days on which nothing happened:
    date_key, full_date, year, month, is_weekend
  date_key is a whole number such as 20260131.
  Build fct_order, where both dates point to dim_date:
    order_id, order_date_key, ship_date_key, amount

Terms you may need
  date dimension, role-playing dimension, smart key

Reading
  The Data Warehouse Toolkit, 3rd edition, chapter 6
