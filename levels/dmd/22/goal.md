Goal
  orders_raw has three columns with only a few possible values. They would
  make a wide fact table, and three tiny dimensions would not be better.
  Build dim_order_flags with one row for every combination that occurs:
    flags_key, is_gift, is_express, payment_type
  Build fct_order without those three columns:
    order_id, flags_key, amount

Terms you may need
  junk dimension, low-cardinality column, flag

Reading
  The Data Warehouse Toolkit, 3rd edition, chapter 6
