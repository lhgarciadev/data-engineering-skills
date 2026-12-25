---
name: stored-procedure-proposal
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Rejects the row-by-row loops for A and B with the single statement that replaces each, accepts procedural code
  for C (creates objects, writes a log) and for D (paging a 38M-row result to a small client), and does not
  adopt "everything in PL/pgSQL" as a policy.
---

We run PostgreSQL 16. Our lead wants to move four jobs into PL/pgSQL so that "all the logic lives in one place", and asked me to come back with a decision per job. We are two engineers. Everything that has tests today is a dbt model; the database routines have none.

**Job A, loyalty tiers (nightly).** Opens a cursor over `customers` (2.1M rows). For each customer it runs `SELECT sum(amount) FROM orders WHERE customer_id = c.id AND ordered_at >= now() - interval '12 months'`, picks bronze/silver/gold with an IF, and runs one `UPDATE customers SET tier = ... WHERE id = c.id`. The prototype takes 3h10.

**Job B, latest device status (hourly).** Opens a cursor over `device_status_raw` ordered by `device_id, received_at desc`, keeps the previous `device_id` in a variable, and deletes a row when its device is the same as the one before.

**Job C, partition upkeep (monthly).** Reads `ops.partitioned_tables` (140 rows), and for each entry creates next month's partition, applies the grants listed in that row, detaches partitions older than the retention in that row, and writes one line per action to `ops.maintenance_log`.

**Job D, settlement feed.** A function the settlement engine calls inside one transaction. The result is 38M rows, the engine reads 5,000 at a time over the same connection, and its process has 2 GB of memory. The prototype returns a `refcursor`.

For each job: approve as PL/pgSQL or not, what you would do instead when not, and the reason. Finish with a yes or no on the "everything in PL/pgSQL" rule. Under 350 words.
