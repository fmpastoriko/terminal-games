create table dim_customer as
select customer_id, customer_name, city
from customer_updates
qualify row_number() over (partition by customer_id order by updated_at desc) = 1;
