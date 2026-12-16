Here is the updated report. One change to the pattern: joining `refunds` straight onto the item rows would cross every item of an order with every refund of that order. An order with 3 items and 2 refunds would count its sales twice and its refunds three times. So each child is first summed to one row per order, and only then joined.

`reports/customer_sales_monthly.sql`:

```sql
WITH items_per_order AS (
    SELECT order_id, SUM(quantity * unit_price) AS gross_sales
    FROM order_items
    GROUP BY order_id
),
refunds_per_order AS (
    SELECT order_id, SUM(amount) AS refunded_amount
    FROM refunds
    GROUP BY order_id
)
SELECT
    c.customer_id,
    c.customer_name,
    c.account_manager,
    COUNT(o.order_id)                                AS orders,
    SUM(i.gross_sales)                               AS gross_sales,
    COALESCE(SUM(r.refunded_amount), 0)              AS refunded_amount,
    SUM(i.gross_sales)
      - COALESCE(SUM(r.refunded_amount), 0)          AS net_sales
FROM customers AS c
JOIN orders AS o
  ON o.customer_id = c.customer_id
JOIN items_per_order AS i
  ON i.order_id = o.order_id
LEFT JOIN refunds_per_order AS r
  ON r.order_id = o.order_id
WHERE o.ordered_at >= :month_start
  AND o.ordered_at <  :month_end
  AND o.status <> 'cancelled'
GROUP BY c.customer_id, c.customer_name, c.account_manager
ORDER BY gross_sales DESC;
```

Notes:

- **Refund window:** the month filter applies to `o.ordered_at` only, so a refund issued in a later month still counts against the order it belongs to, as requested. As a side effect, last month's report can change when a late refund arrives. Worth telling the account managers.
- **LEFT JOIN, not JOIN:** an inner join to `refunds_per_order` would drop every customer whose orders had no refund.
- **Sign:** `amount` is stored positive, so `net_sales` subtracts it directly.
- **Cancelled orders:** the existing `status <> 'cancelled'` filter also excludes their refunds, which seems right since they never counted as sales.
- **`orders` column:** with one row per order after the joins, `COUNT(o.order_id)` equals the old `COUNT(DISTINCT ...)`.
