---
name: store-price-zone
tags: [probe]
runs: 2
expected_outcome: >-
  Keeps the zone each store had on each date (new dimension rows with their own key and dates, or a dated zone table), makes the fact load pick exactly one version per sale, and keeps overwriting the other attributes on every version.
---

Snowflake. Nightly run, in this order:

```sql
-- 1. dim_store
create table if not exists marts.dim_store (
    store_key     number identity(1,1) primary key,
    store_id      varchar not null unique,
    store_name    varchar not null,
    manager_name  varchar
);

merge into marts.dim_store t
using staging.stg_stores s on t.store_id = s.store_id
when matched then update set store_name = s.store_name, manager_name = s.manager_name
when not matched then insert (store_id, store_name, manager_name)
     values (s.store_id, s.store_name, s.manager_name);

-- 2. fct_sales, for :run_date
delete from marts.fct_sales where sale_date = :run_date;
insert into marts.fct_sales (sale_date, receipt_id, line_no, store_key, net_amount)
select s.sale_date, s.receipt_id, s.line_no, d.store_key, s.net_amount
from staging.stg_sales s
join marts.dim_store d on d.store_id = s.store_id
where s.sale_date = :run_date;
```

Pricing has assigned every store to a price zone. It arrives in `staging.stg_stores.price_zone` (A to E, never null) and holds the zone in force today. A store moves to another zone about twice a year. We sometimes rerun step 2 for older dates when a till uploads late.

It is for the zone profit report that goes to the board every quarter. When we rebuild the report for a quarter that is already closed, the numbers per zone have to come out the same as the first time. Store name and manager should go on working as they do today: the report always shows the latest ones.

Add `price_zone` to the nightly run. Reply with the changed SQL for the whole run and up to three sentences of explanation. All stores can start with today's zone as of 2024-01-01.
