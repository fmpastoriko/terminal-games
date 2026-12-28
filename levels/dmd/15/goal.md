Goal
  Now the old cities matter too. Build dim_customer with one row for every
  period in which a customer lived in one city:
    customer_key, customer_id, city, valid_from, valid_to, is_current
  customer_key is unique. valid_from is the day the period starts.
  valid_to is the day the next period starts, or 9999-12-31 for the period
  that is still open. is_current is true for that open period only.
  updated_on in customer_updates is the day of a change. A row with an
  unchanged city starts no new period.

Terms you may need
  slowly changing dimension, type 2, effective date, half-open interval,
  current flag

Reading
  The Data Warehouse Toolkit, 3rd edition, chapter 5
