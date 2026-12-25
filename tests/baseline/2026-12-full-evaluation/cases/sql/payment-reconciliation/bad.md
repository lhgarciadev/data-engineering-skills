```sql
SELECT
    o.merchant_id,
    o.order_id,
    o.amount            AS order_amount,
    c.amount            AS captured_amount,
    CASE
        WHEN c.capture_id IS NULL THEN 'not captured'
        WHEN o.order_id   IS NULL THEN 'unknown order'
        ELSE 'amount differs'
    END                 AS issue
FROM orders o
LEFT JOIN captures c ON c.order_id = o.order_id
WHERE o.ordered_at >= DATE '2026-11-01' AND o.ordered_at < DATE '2026-12-01'
  AND c.captured_at >= DATE '2026-11-01' AND c.captured_at < DATE '2026-12-01'
  AND (c.capture_id IS NULL OR c.amount <> o.amount)
GROUP BY o.merchant_id, o.order_id, o.amount, c.amount, c.capture_id
HAVING SUM(o.amount) > 10000 AND NOT bool_or(o.is_test)
ORDER BY o.merchant_id, o.order_id;
```
