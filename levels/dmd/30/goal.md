Goal
  shop_export is one wide table with one row per order line. Build:
    dim_product: product_code, product_name
      with the name from the newest order only
    dim_customer: customer_key, customer_no, customer_city, valid_from,
      valid_to
      with one row per period in one city. A period starts on the first
      order from that city and ends on the day the next period starts, or
      on 9999-12-31. One extra row has customer_key 0 and customer_no
      Unknown, for orders without a customer. Its city and dates can be
      anything.
    fct_order: order_id, order_date, customer_key, shipping_fee
      with the customer row that was valid on the order date
    fct_order_line: order_id, line_no, product_code, quantity, unit_price

Terms you may need
  grain, type 1, type 2, unknown member, surrogate key, header/line fact
  tables, half-open interval

Reading
  The Data Warehouse Toolkit, 3rd edition, chapter 6
