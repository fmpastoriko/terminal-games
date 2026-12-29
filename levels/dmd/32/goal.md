Goal
  products_copy is a full copy of a shop table. product_log has every change
  made to that table since the copy, read from the database log:
    log_pos, op, product_id, product_name, price, updated_at
  op is c for an insert, u for an update and d for a delete. A c or u row
  holds the whole row after the change, a d row holds only the product_id.
  log_pos is the order in which the changes happened. Rows can arrive late,
  and some arrive twice.
  Build products_now with the rows the shop table has now:
    product_id, product_name, price, updated_at

Terms you may need
  change data capture, upsert, tombstone, at-least-once delivery,
  idempotent, log sequence number

Reading
  https://debezium.io/documentation/reference/stable/tutorial.html
