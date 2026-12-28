Goal
  sales_raw has one row per order line. The shipping fee is charged once per
  order but repeated on every line.
  Build fct_order and fct_order_line so that total shipping and revenue per
  product are both correct. shipping_fee must not sit on the lines.
  Keep the column names from sales_raw.

Terms you may need
  grain, header/line fact tables, fan-out, additive measure

Reading
  The Data Warehouse Toolkit, 3rd edition, chapter 6
