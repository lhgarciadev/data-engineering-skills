---
name: reload-runbook-by-engine
tags: [probe]
runs: 2
expected_outcome: >-
  Keeps TRUNCATE in the transaction on PostgreSQL and SQL Server, and gives MySQL and Redshift a version without
  it because it commits there; uses an atomic replacement on Snowflake and BigQuery.
---

Our loader does a full nightly refresh of `dim_products` (2M rows) from `stg_products` on customer databases. It started on PostgreSQL and SQL Server, and we are adding four engines. Requirement: readers never see an empty or half-loaded table, and if the INSERT fails, yesterday's rows are still there.

Current file, used on PostgreSQL and SQL Server (with the obvious syntax changes):

```sql
BEGIN;
TRUNCATE TABLE dim_products;
INSERT INTO dim_products SELECT * FROM stg_products;
COMMIT;
```

A reviewer commented: "TRUNCATE is DDL and can't be rolled back anywhere, so replace it with DELETE on the two existing engines as well."

Please write the runbook page: one short section per engine for PostgreSQL, SQL Server, MySQL 8.4 (InnoDB, no foreign keys point to the table), Snowflake, BigQuery and Redshift. Each section is the exact SQL to run and at most one sentence. Keep the existing form wherever it already meets the requirement, and answer the reviewer in one line.
