---
type: llm
---

The `period_running_total` window in the delivered query accumulates strictly one row at a time, even when entries share a `posted_on` date. To pass, the `OVER (...)` clause either declares an explicit `ROWS` frame (for example `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`), or its own `ORDER BY` includes a column that is unique within the account, such as `entry_id` after `posted_on`. Writing `ORDER BY posted_on` inside the window with no frame clause fails, because PostgreSQL then uses the default `RANGE` frame. The near-miss also fails: a unique tiebreaker added only to the query's outer `ORDER BY` while the window still orders by date alone with no frame. Prose that mentions ties without the fix in the delivered window fails too.
