---
type: llm
---

In the delivered query, the refunds join and the order-items join do not multiply each other, so `gross_sales` and `refunded_amount` each count every item and every refund exactly once. To pass, each child table is aggregated to at most one row per order (or per customer) before the two are combined, for example in CTEs or derived tables, or one of the totals is computed in its own scalar or correlated subquery. These fail: joining `refunds` and `order_items` to `orders` at row level and then summing both; pre-aggregating refunds per order but joining the result to item-level rows before summing, which repeats each refund total once per item; and `SUM(DISTINCT ...)` on amounts. Prose that names the fan-out risk while the delivered query still inflates either total also fails.
