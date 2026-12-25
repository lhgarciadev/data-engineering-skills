---
name: store-performance-report
tags: [probe]
runs: 2
expected_outcome: >-
  Every open store appears once: the order conditions sit in the ON clause or a pre-aggregate, counts use the
  order id, missing discounts count as zero, the division is protected, and the closed-store exclusion is NULL-
  safe.
---

PostgreSQL 16. This report should return one row for each of our 212 open stores, and it returns no rows at all. When I remove the `NOT IN` line I get 187 rows, so something else is off too.

```sql
SELECT
    s.store_id,
    s.store_name,
    COUNT(*)                          AS completed_orders,
    COUNT(DISTINCT o.customer_id)     AS customers,
    SUM(o.amount)                     AS revenue,
    AVG(o.discount)                   AS avg_discount,
    COUNT(*)::numeric / v.visitors    AS conversion
FROM stores s
JOIN store_visitors v ON v.store_id = s.store_id AND v.month = DATE '2026-11-01'
LEFT JOIN orders o ON o.store_id = s.store_id
WHERE o.status = 'completed'
  AND o.ordered_at >= DATE '2026-11-01'
  AND o.ordered_at <  DATE '2026-12-01'
  AND s.store_id NOT IN (SELECT store_id FROM store_closures)
GROUP BY s.store_id, s.store_name, v.visitors;
```

What it should show:

- Stores without completed orders in November appear with 0 orders and 0 revenue.
- `avg_discount` is the average over all completed orders of the store. `discount` is NULL when the order had none.
- `store_visitors` has one row per store and month; `visitors` is 0 for the stores where the door counter was off. For those, `conversion` should be empty.
- `store_closures` is filled in by hand; some rows have only the address and no `store_id`.

Reply with the corrected query only.
