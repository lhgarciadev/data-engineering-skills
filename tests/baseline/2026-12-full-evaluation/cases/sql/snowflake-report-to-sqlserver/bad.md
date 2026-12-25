```sql
SELECT
    o.order_id,
    o.customer_id,
    o.ordered_at::date                                   AS order_day,
    o.amount * o.fx_rate                                 AS amount_eur,
    LAST_VALUE(o.status) OVER (
        PARTITION BY o.customer_id
        ORDER BY o.ordered_at, o.order_id)               AS latest_status
FROM dbo.orders o
WHERE amount_eur > 100
  AND o.ordered_at >= CAST(GETDATE() AS date) - INTERVAL '90 days'
  AND o.cancel_reason <> 'test'
QUALIFY ROW_NUMBER() OVER (
    PARTITION BY o.customer_id
    ORDER BY o.ordered_at DESC, o.order_id DESC) <= 5
ORDER BY o.customer_id, o.ordered_at DESC;
```
