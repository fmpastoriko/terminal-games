Goal
  Every night the full customer list and the open orders arrive again.
  Store them so that nothing is ever overwritten. A hash key is the md5 of
  the business key, for example md5(customer_no).
    hub_customer: customer_hk, customer_no, load_date
    hub_order: order_hk, order_no, load_date
    link_order_customer: order_hk, customer_hk, load_date
    sat_customer: customer_hk, load_date, customer_name, city
  In the hubs and the link load_date is the first night a row arrived.
  sat_customer gets a row only when the name or the city changed since the
  night before.

Terms you may need
  data vault, hub, link, satellite, business key, hash key

Reading
  https://en.wikipedia.org/wiki/Data_vault_modeling
