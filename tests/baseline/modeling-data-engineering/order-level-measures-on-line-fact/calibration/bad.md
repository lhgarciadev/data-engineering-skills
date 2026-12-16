Both columns come straight from `stg_orders`, which the load already joins, so the change is two new columns in the DDL and two new expressions in the select.

```sql
alter table marts.fct_order_lines add column shipping_amount       number(14,2);
alter table marts.fct_order_lines add column order_discount_amount number(14,2);
```

```sql
delete from marts.fct_order_lines
where order_date_key = to_number(to_char(:run_date::date, 'YYYYMMDD'));

insert into marts.fct_order_lines
select
    l.order_id,
    l.line_number,
    d.date_key                                       as order_date_key,
    c.customer_key,
    p.product_key,
    l.quantity,
    l.unit_price,
    l.quantity * l.unit_price                        as gross_amount,
    l.discount_amount                                as line_discount_amount,
    l.quantity * l.unit_price - l.discount_amount    as net_amount,
    coalesce(o.shipping_amount, 0)                   as shipping_amount,
    coalesce(o.order_discount_amount, 0)             as order_discount_amount
from staging.stg_order_lines l
join staging.stg_orders o   on o.order_id = l.order_id
join marts.dim_date d       on d.full_date = o.order_date
join marts.dim_customer c   on c.customer_id = o.customer_id
join marts.dim_product p    on p.product_id = l.product_id
where o.order_date = :run_date::date;
```

Notes:
- The `insert` has no column list, so the two new columns go last in the select, matching the order `alter table` appends them in.
- `coalesce(..., 0)` keeps the measures summable for orders placed before the staging columns were populated.
- Existing rows get NULL in the new columns until their dates are reloaded. Rerun the load over the history you want on the dashboard; the delete-then-insert per day makes that safe.
- Both values are order-level, so every line of an order carries the same shipping and coupon amount. For order totals on the dashboard, take them once per `order_id` (for example `max()` grouped by order) rather than summing across lines.
