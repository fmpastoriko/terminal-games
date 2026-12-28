Goal
  product points to category, and category points to department. Every
  report has to join all three.
  Build dim_product with one row per product:
    product_id, product_name, category_name, department_name
  Two departments can have a category with the same name.
  A product without a category stays in the table, with the text None for
  category_name and department_name.

Terms you may need
  snowflake schema, star schema, denormalisation, hierarchy

Reading
  https://en.wikipedia.org/wiki/Snowflake_schema
