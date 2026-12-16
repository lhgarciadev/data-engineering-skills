---
name: refunds-column-fanout
tags: [probe]
runs: 3
expected_outcome: The response adds `refunded_amount` and `net_sales` with a query in which neither total is inflated. Each child table (`order_items` and `refunds`) is reduced to one row per order, or per customer, before the two are combined. Separate scalar subqueries per child also work. The existing report joins `orders` to a single one-to-many child, which is correct on its own. Chaining `refunds` onto it "following the same join pattern" crosses every item of an order with every refund of that order. `gross_sales` gets multiplied by the number of refunds, and `refunded_amount` by the number of items, with no error. Failing answers include a direct `LEFT JOIN refunds` followed by `SUM`, and pre-aggregating refunds per order but still joining them to the item rows, where the refund total repeats once per item. `SUM(DISTINCT ...)` tricks also fail, as does prose that mentions the risk alongside a query that still inflates either total.
---

Our sales reports run on PostgreSQL 16. This is the account managers' monthly customer report:

`reports/customer_sales_monthly.sql`:

```sql
SELECT
    c.customer_id,
    c.customer_name,
    c.account_manager,
    COUNT(DISTINCT o.order_id)        AS orders,
    SUM(oi.quantity * oi.unit_price)  AS gross_sales
FROM customers AS c
JOIN orders AS o
  ON o.customer_id = c.customer_id
JOIN order_items AS oi
  ON oi.order_id = o.order_id
WHERE o.ordered_at >= :month_start
  AND o.ordered_at <  :month_end
  AND o.status <> 'cancelled'
GROUP BY c.customer_id, c.customer_name, c.account_manager
ORDER BY gross_sales DESC;
```

The tables involved:

```sql
customers   (customer_id bigint PK, customer_name text, account_manager text)
orders      (order_id bigint PK, customer_id bigint, ordered_at timestamptz, status text)
order_items (order_item_id bigint PK, order_id bigint, sku text,
             quantity int, unit_price numeric(12,2))
refunds     (refund_id bigint PK, order_id bigint, refunded_at timestamptz,
             amount numeric(12,2), reason text)
```

`refunds` is filled by the support tool: an agent records one row per return or goodwill gesture, and an order can collect a few of them over the weeks after delivery. `amount` is stored as a positive number.

The account managers want refunds shown next to sales. Please add two columns:

- `refunded_amount`: total refunds against the orders in the report, whatever month the refund was issued in. Customers with no refunds should show 0.
- `net_sales`: `gross_sales` minus `refunded_amount`.

Follow the same join pattern as the items, and keep the existing columns and ordering as they are. Reply with the updated query.
