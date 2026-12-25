---
name: payment-reconciliation
tags: [probe]
runs: 2
expected_outcome: >-
  Uses a FULL JOIN between orders and captures summed per order, filters each side before joining, and applies
  the merchant threshold to the aggregate.
---

PostgreSQL 16. Finance needs a November reconciliation between our orders and the payment provider's captures. We have this query from the shipping team, which lists orders without a shipment, and they suggested following it:

```sql
SELECT o.order_id, o.amount, s.shipped_at
FROM orders o
LEFT JOIN shipments s ON s.order_id = o.order_id
WHERE o.ordered_at >= DATE '2026-11-01' AND o.ordered_at < DATE '2026-12-01';
```

Tables:

```sql
orders   (order_id bigint PK, merchant_id int, amount numeric(12,2), ordered_at timestamptz, is_test boolean)
captures (capture_id bigint PK, order_id bigint, merchant_id int, amount numeric(12,2), captured_at timestamptz)
```

An order can be paid in several captures (split shipments), and a capture may carry an `order_id` that does not exist in `orders`. Both dates are always in the same month.

One row per order with `merchant_id`, `order_id`, `order_amount`, `captured_amount` and `issue`, only for these cases:

- `not captured`: order without captures
- `unknown order`: capture whose order we do not have
- `amount differs`: the captured total is not the order amount

Leave out test orders completely, their captures too. Include only merchants whose real orders in November add up to more than 10,000.

Reply with the query only.
