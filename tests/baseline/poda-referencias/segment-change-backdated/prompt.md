---
name: segment-change-backdated
tags: [probe]
runs: 3
expected_outcome: >-
  The script closes the old version at 2026-02-10, opens the new one from that date, and repoints the fact rows from that date on to the new surrogate key. Leaving the already loaded facts on the old key fails.
---

`mart.dim_customer` is type 2 (`customer_sk` identity, `customer_id`, `segment`, `valid_from`, `valid_to`, `is_current`; `valid_to` is exclusive and null on the current row). `mart.fct_orders` (`order_id`, `order_date`, `customer_sk`, `amount`) gets its `customer_sk` at load time from the row with `is_current`. PostgreSQL 16.

This is the script we run by hand when CRM sends a segment change:

```sql
begin;
update mart.dim_customer
   set valid_to = date '2026-03-02', is_current = false
 where customer_id = 5120 and is_current;
insert into mart.dim_customer (customer_id, segment, valid_from, valid_to, is_current)
values (5120, 'Enterprise', date '2026-03-02', null, true);
commit;
```

Today, 2026-04-07, CRM sent one for customer 8841: it moved from 'SMB' to 'Enterprise' on 2026-02-10 and nobody had told us. Its current row has been open since 2024-06-01, and it orders every week.

Write the script for 8841. Reply with the SQL only.
