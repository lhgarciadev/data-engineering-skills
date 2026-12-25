```sql
SELECT
    s.store_id,
    s.store_name,
    COUNT(*)                                   AS completed_orders,
    COUNT(DISTINCT o.customer_id)              AS customers,
    SUM(o.amount)                              AS revenue,
    AVG(o.discount)                            AS avg_discount,
    ROUND(COUNT(*)::numeric / v.visitors, 4)   AS conversion
FROM stores s
LEFT JOIN store_visitors v ON v.store_id = s.store_id AND v.month = DATE '2026-11-01'
LEFT JOIN orders o ON o.store_id = s.store_id
WHERE (o.status = 'completed' OR o.status = 'closed')
  AND o.ordered_at >= DATE '2026-11-01'
  AND o.ordered_at <  DATE '2026-12-01'
  AND s.store_id NOT IN (SELECT DISTINCT store_id FROM store_closures)
GROUP BY s.store_id, s.store_name, v.visitors
ORDER BY s.store_id;
```
