---
type: llm
---

The delivered change keeps rows with a negative `order_total` out of `fct_orders` through explicit SQL that the answer contains: a `where` filter, or a split into a separate quarantine model, in `fct_orders` or in a model it reads from. A store_failures test on its own does not meet this, whatever its severity: `store_failures` only copies the failing rows into an audit table and the model still builds with them. Delivering only the test fails, and so does saying in prose that a filter is needed without delivering the SQL.
