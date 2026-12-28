Goal
  transactions has a row only when money moves.
  Build fct_account_month with one row per account and month, from the
  month of the account's first transaction up to June 2026:
    account_id, month_end, balance
  month_end is the last day of the month. balance is the money on the
  account at the end of that day, also in months without a transaction.
  Balances of different accounts can be added up, balances of different
  months can not.

Terms you may need
  periodic snapshot fact table, semi-additive measure, running total,
  date spine

Reading
  The Data Warehouse Toolkit, 3rd edition, chapter 4
