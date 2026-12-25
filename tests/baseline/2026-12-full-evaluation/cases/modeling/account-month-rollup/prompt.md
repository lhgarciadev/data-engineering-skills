---
name: account-month-rollup
tags: [probe]
runs: 2
expected_outcome: >-
  Takes the wallet balance at the end of the month (or its daily average) per account before adding accounts together, and recomputes the SLA percentage and the price per seat from their summed components instead of summing or averaging the daily values.
---

This builds the monthly region report from our daily account fact (Snowflake):

```sql
create or replace table marts.rpt_region_month as
select
    d.year_month,
    r.region_name,
    sum(f.signups)          as signups,
    sum(f.invoiced_amount)  as invoiced_amount
from marts.fct_account_day f
join marts.dim_date   d on d.date_key   = f.date_key
join marts.dim_region r on r.region_key = f.region_key
group by 1, 2;
```

`fct_account_day` has one row per account per calendar day, for every active account:

```
date_key             number
account_key          number
region_key           number   -- an account never changes region
signups              number
invoiced_amount      number(14,2)
wallet_balance       number(14,2)  -- prepaid balance at the end of the day
tickets_closed       number
tickets_within_sla   number
sla_pct              number(5,2)   -- tickets_within_sla / tickets_closed * 100, null when no tickets
seats_billed         number
seat_revenue         number(14,2)
avg_price_per_seat   number(10,2)  -- seat_revenue / seats_billed, null when no seats
```

Treasury and Support want three more columns in the report: `wallet_balance`, `sla_pct` and `avg_price_per_seat`. Please add them next to the existing measures.

Reply with the full statement and at most two sentences of notes.
