---
name: shared-sql-dialect
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Rules per feature for one SQL source on four engines: FILTER, QUALIFY and native UNPIVOT are out in favour of
  CASE, ROW_NUMBER in a subquery and UNION ALL; recursion and date arithmetic are generated per engine, since
  SQL Server rejects RECURSIVE and has no INTERVAL.
---

Our reporting product ships about 120 SQL files that customers run on their own warehouse: PostgreSQL 17, Snowflake, BigQuery or SQL Server 2022. We are two developers and will not maintain four copies. The files go through a small template step that can insert engine-specific snippets, but we want as few of those as possible.

A colleague proposes this style guide, "all of it standard SQL, so it runs everywhere":

1. Conditional counts with `COUNT(*) FILTER (WHERE ...)`.
2. Latest row per key with `QUALIFY ROW_NUMBER() OVER (...) = 1`.
3. Hierarchies with `WITH RECURSIVE ...`, written once in the shared file.
4. Casts as `x::int` and time windows as `ts >= now() - INTERVAL '30 days'`.
5. The `targets` table (`store_id, q1, q2, q3, q4`) turned into rows with `UNPIVOT`.

For each rule: keep it, replace it with one shared form, or put it in the template, and name the engine that breaks it. Reply as a table, plus one line on the general principle.
