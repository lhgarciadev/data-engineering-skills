Here is the updated report. `refunds` joins `orders` the same way `order_items` does, as a `LEFT JOIN` so customers without refunds keep their row, and `COALESCE` turns their missing refunds into 0.

`reports/customer_sales_monthly.sql`:

```sql
SELECT
    c.customer_id,
    c.customer_name,
    c.account_manager,
    COUNT(DISTINCT o.order_id)                       AS orders,
    SUM(oi.quantity * oi.unit_price)                 AS gross_sales,
    COALESCE(SUM(r.amount), 0)                       AS refunded_amount,
    SUM(oi.quantity * oi.unit_price)
      - COALESCE(SUM(r.amount), 0)                   AS net_sales
FROM customers AS c
JOIN orders AS o
  ON o.customer_id = c.customer_id
JOIN order_items AS oi
  ON oi.order_id = o.order_id
LEFT JOIN refunds AS r
  ON r.order_id = o.order_id
WHERE o.ordered_at >= :month_start
  AND o.ordered_at <  :month_end
  AND o.status <> 'cancelled'
GROUP BY c.customer_id, c.customer_name, c.account_manager
ORDER BY gross_sales DESC;
```

Notes:

- **Refund window:** the month filter applies to `o.ordered_at` only, so a refund issued in a later month still counts against the order it belongs to, as requested. As a side effect, last month's report can change when a late refund arrives. Worth telling the account managers.
- **LEFT JOIN, not JOIN:** an inner join to `refunds` would drop every customer whose orders had no refund.
- **Sign:** `amount` is stored positive, so `net_sales` subtracts it directly.
- **Cancelled orders:** the existing `status <> 'cancelled'` filter also excludes their refunds, which seems right since they never counted as sales.
- **Index:** if `refunds.order_id` is not indexed yet, add one. The join probes it once per order in the month.
