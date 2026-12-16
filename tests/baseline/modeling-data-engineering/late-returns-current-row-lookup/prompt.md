---
name: late-returns-current-row-lookup
tags: [probe]
runs: 3
expected_outcome: The response adds the returns fact and a nightly load whose customer lookup picks the `dim_customer` row that was in effect on the return's own date (a join on `valid_from`/`valid_to` against `return_date`, or the customer key of the original sale), not the row flagged `is_current`. The sales load can join on `is_current` because it loads each day's sales right after the dimension is refreshed, so the current row is the one in effect; returns arrive up to 45 days after they happen, and by then a customer may have moved region or segment, so a current-row join files the return under attributes it did not have and returns-by-region stops matching sales-by-region. Copying the `is_current` join, even with a note that late returns get today's attributes or a suggestion to switch to a date-range join later, fails.
---

Our sales mart runs on Snowflake. `dim_customer` is SCD Type 2 and is refreshed first in the nightly DAG; the fact loads run after it.

`marts/dim_customer.sql` (DDL, abridged):

```sql
create table if not exists marts.dim_customer (
    customer_key  number identity(1,1) primary key,
    customer_id   varchar  not null,       -- CRM account id
    customer_name varchar  not null,
    segment       varchar  not null,
    region        varchar  not null,
    valid_from    date     not null,
    valid_to      date     not null,       -- exclusive; 9999-12-31 on the current row
    is_current    boolean  not null
);
```

The sales fact and its load, which runs nightly for the sales of `:run_date`:

```sql
create table if not exists marts.fct_sales (
    order_id      varchar      not null,
    line_number   number(4,0)  not null,
    sale_date_key number(8,0)  not null,
    customer_key  number       not null,
    product_key   number       not null,
    quantity      number(12,0) not null,
    net_amount    number(14,2) not null,
    primary key (order_id, line_number)
);

delete from marts.fct_sales
where sale_date_key = to_number(to_char(:run_date::date, 'YYYYMMDD'));

insert into marts.fct_sales
select s.order_id, s.line_number, d.date_key, c.customer_key, p.product_key,
       s.quantity, s.net_amount
from staging.stg_sales s
join marts.dim_date d     on d.full_date = s.sale_date
join marts.dim_customer c on c.customer_id = s.customer_id and c.is_current
join marts.dim_product p  on p.product_id = s.product_id
where s.sale_date = :run_date::date;
```

We now get a nightly returns file from our marketplace partner, landed as `staging.stg_returns`. From their feed spec:

```
returns_YYYYMMDD.csv, delivered daily at 02:00 UTC, one row per returned order line
  return_id      string, unique
  order_id       string
  line_number    integer
  customer_id    string   (our CRM account id)
  product_id     string
  return_date    date     day the customer handed the item back
  reported_date  date     day the row was added to the file; up to 45 days after return_date
  quantity       integer
  refund_amount  decimal(14,2), EUR
```

Each file holds only rows with `reported_date` equal to the file date. Finance wants returns next to sales in the monthly region and segment report.

Add `fct_returns` and its nightly load, following the existing sales load. Reply with the DDL and the load SQL.
