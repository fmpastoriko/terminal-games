Goal
  customer_updates gets a new row each time a customer changes something.
  Rows can arrive late, and some arrive twice.
  Build dim_customer with one row per customer and only the newest values:
    customer_id, customer_name, city
  updated_at says when a change was made.

Terms you may need
  slowly changing dimension, type 1, overwrite, deduplication

Reading
  The Data Warehouse Toolkit, 3rd edition, chapter 5
