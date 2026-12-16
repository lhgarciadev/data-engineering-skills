Here is the updated script. `TRUNCATE` replaces the `DELETE`, and the `VACUUM` is gone: `TRUNCATE` deallocates the table's blocks instead of marking rows deleted, so there is nothing left to reclaim.

`sql/nightly/customer_ltv.sql`:

```sql
-- Rebuild analytics.customer_ltv from the curated layer.
BEGIN;

TRUNCATE analytics.customer_ltv;

INSERT INTO analytics.customer_ltv
    (customer_id, first_order_at, last_order_at, orders, lifetime_value, refreshed_at)
SELECT
    o.customer_id,
    MIN(o.ordered_at),
    MAX(o.ordered_at),
    COUNT(*),
    SUM(o.net_amount),
    GETDATE()
FROM curated.orders AS o
WHERE o.status = 'completed'
GROUP BY o.customer_id;

COMMIT;

ANALYZE analytics.customer_ltv;
```

Notes:

- **Runtime:** removing the `VACUUM DELETE ONLY` saves the 35 minutes that were pushing the DAG past 03:00. The run is now roughly the 8-10 minute INSERT plus a short `ANALYZE`.
- **ANALYZE kept:** the planner still needs fresh statistics after a full reload. Without them, the dashboard queries can get bad plans on the new data.
- **Permissions:** `TRUNCATE` needs ownership of the table, superuser, or the `TRUNCATE` privilege, which `DELETE` did not. If the Airflow connection's user is not the owner, grant it before the next run: `GRANT TRUNCATE ON TABLE analytics.customer_ltv TO <airflow_user>;`
- **Sort order:** the INSERT writes into an empty table, so the new rows land sorted with no unsorted region to clean up afterwards.
