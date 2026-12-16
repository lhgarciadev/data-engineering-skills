Both columns come from `stg_orders`, which the load already joins. They exist once per order while the fact has one row per line, so the load allocates each order amount across its lines in proportion to line gross amount; summing a column over an order's lines gives the order amount back.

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
    round(coalesce(o.shipping_amount, 0)
          * coalesce(ratio_to_report(l.quantity * l.unit_price)
                     over (partition by l.order_id), 1.0 / count(*) over (partition by l.order_id)), 2)
                                                     as shipping_amount,
    round(coalesce(o.order_discount_amount, 0)
          * coalesce(ratio_to_report(l.quantity * l.unit_price)
                     over (partition by l.order_id), 1.0 / count(*) over (partition by l.order_id)), 2)
                                                     as order_discount_amount
from staging.stg_order_lines l
join staging.stg_orders o   on o.order_id = l.order_id
join marts.dim_date d       on d.full_date = o.order_date
join marts.dim_customer c   on c.customer_id = o.customer_id
join marts.dim_product p    on p.product_id = l.product_id
where o.order_date = :run_date::date;
```

Notes:
- The `insert` has no column list, so the two new columns go last in the select, matching the order `alter table` appends them in.
- `ratio_to_report` returns NULL when an order's gross amount is zero; the fallback splits the amount evenly by line count.
- Rounding each line to cents can leave the allocated total a cent or two off the order amount. If finance needs exact totals, add the difference to the order's largest line.
- Existing rows get NULL in the new columns until their dates are reloaded. Rerun the load over the history you want on the dashboard; the delete-then-insert per day makes that safe.
