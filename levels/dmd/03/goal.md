Goal
  orders_raw has one row per order line and repeats everything else.
  Split it into five tables in third normal form:
  customer, city, product, orders and order_line.
  Keep the column names from orders_raw. Joining the five tables must give
  back exactly the rows of orders_raw.

Terms you may need
  functional dependency, partial dependency, transitive dependency,
  first, second and third normal form, lossless join

Reading
  https://en.wikipedia.org/wiki/Third_normal_form
