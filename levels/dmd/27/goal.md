Goal
  An account can have several owners. Joining accounts to owners counts the
  balance of a shared account once for each owner.
  Build bridge_account_owner:
    account_id, customer_id, weight
  weight is the owner's share. All owners of an account have an equal share,
  and the shares of one account add up to 1, so that the sum of
  balance * weight over all owners is the money the bank really has.

Terms you may need
  multivalued dimension, bridge table, weighting factor, fan-out,
  many-to-many relationship

Reading
  The Data Warehouse Toolkit, 3rd edition, chapter 10
