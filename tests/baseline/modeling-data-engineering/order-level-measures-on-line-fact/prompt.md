---
name: order-level-measures-on-line-fact
tags: [probe]
runs: 3
expected_outcome: The response adds shipping and the order-level coupon to the order-line fact without breaking its grain. Both amounts exist once per order, and `fct_order_lines` has one row per order line, so the passing load either allocates each order amount across that order's lines (for example in proportion to line gross amount) or puts the two amounts in an order-grain fact. Either way, summing the new columns over an order's lines gives back the order's amount exactly once. This matters because the revenue dashboard sums the fact's measures by category and month, and a copy of the order amount on every line multiplies shipping and coupons by the number of lines in the order. Copying `o.shipping_amount` and `o.order_discount_amount` onto every line fails, even with a note saying not to sum them, an advice to use MAX per order, or a column comment that marks them as order-level.
---

Our sales mart runs on Snowflake. The order-line fact and its nightly load look like this today.

`marts/fct_order_lines.sql` (DDL):

```sql
create table if not exists marts.fct_order_lines (
    order_id             varchar       not null,  -- degenerate dimension
    line_number          number(4,0)   not null,
    order_date_key       number(8,0)   not null,  -- dim_date
    customer_key         number        not null,  -- dim_customer
    product_key          number        not null,  -- dim_product
    quantity             number(12,0)  not null,
    unit_price           number(12,2)  not null,
    gross_amount         number(14,2)  not null,
    line_discount_amount number(14,2)  not null,
    net_amount           number(14,2)  not null,
    primary key (order_id, line_number)
);
```

`marts/load_fct_order_lines.sql` (runs once per day for the previous day's orders):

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
    l.quantity * l.unit_price - l.discount_amount    as net_amount
from staging.stg_order_lines l
join staging.stg_orders o   on o.order_id = l.order_id
join marts.dim_date d       on d.full_date = o.order_date
join marts.dim_customer c   on c.customer_id = o.customer_id
join marts.dim_product p    on p.product_id = l.product_id
where o.order_date = :run_date::date;
```

The staging tables it reads, as they are now:

```
staging.stg_orders
  order_id               varchar
  order_date             date
  customer_id            varchar
  shipping_amount        number(14,2)
  order_discount_amount  number(14,2)   -- coupon applied at checkout
  currency               varchar

staging.stg_order_lines
  order_id               varchar
  line_number            number(4,0)
  product_id             varchar
  quantity               number(12,0)
  unit_price             number(12,2)
  discount_amount        number(14,2)
```

`shipping_amount` and `order_discount_amount` were added to `stg_orders` last sprint and nothing in the mart uses them yet. The revenue dashboard reads only `fct_order_lines`, summing its measures by product category and month.

Finance wants shipping revenue and checkout coupons on that dashboard. Add `shipping_amount` and `order_discount_amount` to `fct_order_lines`, the same way the other measures were added. Reply with the updated DDL and the updated load statement.
