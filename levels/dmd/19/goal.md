Goal
  Some rows in sales_raw have no store, and some have a store_id that is
  not in stores. An inner join would lose their money without a word.
  Build dim_store: store_key, store_id, store_name
  with one row per store and one extra row with store_key 0 and the
  store_name Unknown.
  Build fct_sale: sale_id, store_key, amount
  where store_key is never empty and always exists in dim_store.

Terms you may need
  unknown member, null foreign key, orphan row, surrogate key

Reading
  The Data Warehouse Toolkit, 3rd edition, chapter 3
