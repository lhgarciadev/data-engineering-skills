---
name: snowflake-report-to-sqlserver
tags: [probe]
runs: 2
expected_outcome: >-
  Ports the query so that it runs and returns the same rows on SQL Server 2019: expression instead of alias in
  WHERE, an explicit full frame for LAST_VALUE, a CTE instead of QUALIFY, T-SQL casts and dates, and a NULL-safe
  comparison without IS DISTINCT FROM.
---

A customer runs our reporting package on SQL Server 2019 instead of Snowflake, and this query has to return the same rows there:

```sql
SELECT
    o.order_id,
    o.customer_id,
    o.ordered_at::date                                   AS order_day,
    o.amount * o.fx_rate                                 AS amount_eur,
    LAST_VALUE(o.status) OVER (
        PARTITION BY o.customer_id
        ORDER BY o.ordered_at, o.order_id)               AS latest_status
FROM orders o
WHERE amount_eur > 100
  AND o.ordered_at >= CURRENT_DATE - INTERVAL '90 days'
  AND o.cancel_reason IS DISTINCT FROM 'test'
QUALIFY ROW_NUMBER() OVER (
    PARTITION BY o.customer_id
    ORDER BY o.ordered_at DESC, o.order_id DESC) <= 5
ORDER BY o.customer_id, o.ordered_at DESC;
```

`cancel_reason` is NULL for every order that was not cancelled. `latest_status` is the status of the customer's most recent order within the filtered set, repeated on each of their rows.

Reply with the T-SQL query only.
