Goal
  fct_sale has one row per sale. fct_target has one row per store and month,
  and month is the first day of that month.
  Build sales_vs_target with one row per store and month:
    month, store_id, sales, target
  A month with sales but no target has target 0, and a month with a target
  but no sales has sales 0. Neither may be missing.

Terms you may need
  drill across, conformed dimension, grain mismatch, fan-out, full join

Reading
  The Data Warehouse Toolkit, 3rd edition, chapter 4
