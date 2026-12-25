---
name: cte-ban-proposal
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Rejects the three-week conversion: the plan shows that a correlated subquery takes the time, single-use CTEs
  are inlined since PostgreSQL 12, NOT MATERIALIZED covers the rest, pg_stat_statements finds the other slow
  queries, and the opposite rule for SQL Server and BigQuery is also wrong.
---

Our lead proposes two rules and wants my opinion before planning three weeks of work for two people.

> **Rule 1 (PostgreSQL 16):** no more CTEs. In Postgres they are optimization fences. We convert the 140 queries that use them to temp tables.
> **Rule 2 (SQL Server and BigQuery):** the opposite. Put any repeated subquery in a CTE, so that the engine computes it once and reuses the result.

The evidence for rule 1 is this query, which takes 3m42s:

```sql
WITH recent AS (
    SELECT * FROM orders WHERE ordered_at >= now() - interval '90 days'
)
SELECT r.order_id, c.name, r.amount,
       (SELECT count(*) FROM order_notes n WHERE n.order_id = r.order_id) AS notes
FROM recent r
JOIN customers c ON c.customer_id = r.customer_id
ORDER BY r.ordered_at DESC;
```

```
Sort (actual time=221480.112..221702.455 rows=1900000 loops=1)
  Sort Key: orders.ordered_at DESC
  Sort Method: external merge  Disk: 214016kB
  ->  Hash Join (actual time=812.204..218930.611 rows=1900000 loops=1)
        Hash Cond: (orders.customer_id = c.customer_id)
        ->  Index Scan using orders_ordered_at_idx on orders (actual time=0.041..2410.733 rows=1900000 loops=1)
        ->  Hash (actual time=790.118..790.120 rows=640000 loops=1)
              ->  Seq Scan on customers c (actual time=0.010..402.337 rows=640000 loops=1)
        SubPlan 1
          ->  Aggregate (actual time=0.111..0.111 rows=1 loops=1900000)
                ->  Index Scan using order_notes_order_id_idx on order_notes n (actual time=0.031..0.108 rows=6 loops=1900000)
Execution Time: 221911.870 ms
```

We do not know which other queries are slow: `SELECT * FROM pg_stat_statements` says the relation does not exist. There is a maintenance window every Sunday.

What do I answer? Verdict on each rule, what to do with this query (include the SQL), and what to do in place of the three weeks. Under 350 words.
