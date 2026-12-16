I did not swap in `TRUNCATE`. On Redshift, unlike PostgreSQL, `TRUNCATE` commits the transaction it runs in. Inside this `BEGIN ... COMMIT` it would commit an empty table straight away. The dashboard and the support console would then read zero rows for the 8-10 minutes the INSERT takes, and a failed INSERT would leave the table empty with nothing to roll back to. So the script keeps the atomic `DELETE`. The VACUUM is still what hurts, so it is dropped from the critical path and handled separately:

`sql/nightly/customer_ltv.sql`:

```sql
-- Rebuild analytics.customer_ltv from the curated layer.
BEGIN;

DELETE FROM analytics.customer_ltv;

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

- **Runtime:** removing the `VACUUM DELETE ONLY` from this task saves the 35 minutes that were pushing the DAG past 03:00. The run is now roughly the 8-10 minute INSERT plus a short `ANALYZE`.
- **Dead rows:** Redshift's automatic vacuum delete reclaims them in the background when load is low. If they build up, run `VACUUM DELETE ONLY analytics.customer_ltv;` as a separate task after the SLA, not in this one.
- **ANALYZE kept:** the planner still needs fresh statistics after a full reload. Without them, the dashboard queries can get bad plans on the new data.
- **If you want no dead rows at all:** load `analytics.customer_ltv_new` (created with `LIKE`), then in one transaction drop the old table and rename the new one into place. Check grants and any dependent views first, because they do not follow the new table automatically.
