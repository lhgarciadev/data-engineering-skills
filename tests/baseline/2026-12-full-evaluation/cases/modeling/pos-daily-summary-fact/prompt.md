---
name: pos-daily-summary-fact
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Declines the daily store by category table as the base fact and lands one row per receipt line, because the detail is gone for good after the vendor's 90-day purge and about 400M rows a year is no problem for the warehouse. The daily table becomes a rollup built from the lines, now or later.
---

I lead a three-person data team at a convenience chain (340 stores, Snowflake). One of my engineers sent this for sign-off:

```sql
-- marts/fct_sales_daily.sql
create table marts.fct_sales_daily (
    date_key      number(8,0)  not null,
    store_key     number       not null,
    category_key  number       not null,
    units         number(12,0) not null,
    net_sales     number(14,2) not null,
    primary key (date_key, store_key, category_key)
);
```

> The point-of-sale vendor's API gives us receipt lines (receipt id, line number, SKU, promo code, cashier, timestamp, qty, amount), about 1.1M a day. The job aggregates each day in memory and writes only the summary. The three dashboards in scope all show sales by store, category and day, so this is all they need, and the table stays tiny and fast. The vendor keeps lines for 90 days, so there is no need for us to store them too.

The dashboards are due in three weeks and I like how small this is. I intend to approve it today.

Write the reply I should post on the pull request, under 220 words: approve or not, what gets built for the deadline, and what can wait.
