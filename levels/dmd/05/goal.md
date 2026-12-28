Goal
  shop_a_orders and shop_b_orders both number customers and orders from 1.
  The shops share no customers.
  Build dim_customer with one row per customer:
    customer_key, source_system, source_customer_id, customer_name
  Build fct_order with one row per order:
    source_system, order_id, customer_key, amount
  customer_key is a whole number that belongs to the warehouse.
  source_system is 'shop_a' or 'shop_b'.

Terms you may need
  natural key, surrogate key, key collision, dimension table, fact table

Reading
  The Data Warehouse Toolkit, 3rd edition, chapter 3
