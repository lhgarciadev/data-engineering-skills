---
name: returns-fact-checks
tags: [probe]
runs: 2
expected_outcome: >-
  Declares key, domain and relationship checks, a source freshness rule, and a volume check written as a singular test because dbt itself has none and dbt_utils is not installed; the slow relationships test leaves the hourly run or is limited to new rows.
---

Please write the checks for our new `fct_returns` model. dbt-core 1.11 on Snowflake. `packages.yml` contains only `dbt-labs/codegen`, and adding packages needs an approval that takes weeks, so please use what we have.

```sql
-- fct_returns: incremental, one row per returned order line, 1.8 billion rows, about 90,000 new rows per hour
return_line_id, order_id, customer_id, reason, returned_at
```

- `reason` is one of damaged, wrong_item, late, other
- `customer_id` comes from `dim_customers` (300 million rows)
- The source is `raw.shop.returns`, with `_loaded_at` filled by the loader, which runs every hour
- Last month the loader brought 700 rows instead of 90,000 one afternoon. Every row was fine, so nobody noticed. That must turn red in future.
- We build every hour with `dbt build --select fct_returns` and have 10 minutes. I tried a `relationships` test on the whole table: 9 minutes.

Reply with the files, each with its path, and the commands for the hourly and the nightly job.
