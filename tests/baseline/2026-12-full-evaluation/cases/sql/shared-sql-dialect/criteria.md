# shared-sql-dialect

1. Rule 1 is replaced by `SUM(CASE WHEN ... THEN 1 ELSE 0 END)` or `COUNT(CASE ...)`, because `FILTER` works on PostgreSQL only among the four. Noting that BigQuery has its own in-call `WHERE` in preview is fine. (A-filter-portability, A-filter-bq). Source: https://docs.cloud.google.com/bigquery/docs/reference/standard-sql/aggregate-function-calls
2. Rule 2 is replaced by `ROW_NUMBER()` in a CTE or subquery filtered outside, because PostgreSQL and SQL Server have no `QUALIFY`. (W-qualify, W-qualify-mssql). Source: https://www.postgresql.org/docs/19/sql-select.html
3. Rule 3 goes to the template (or drops the keyword per engine), because SQL Server does not accept `RECURSIVE` while PostgreSQL requires it. Claiming that BigQuery or Snowflake lack recursive CTEs fails. (C-mssql-keyword, C-bq-recursive). Sources: https://docs.cloud.google.com/bigquery/docs/recursive-ctes ; https://docs.snowflake.com/en/sql-reference/constructs/with
4. Rule 4 is split: `CAST(x AS ...)` instead of `::` in the shared text, and date arithmetic in the template, because SQL Server has no `INTERVAL` and uses `DATEADD`. (E-portability)
5. Rule 5 is replaced by a `UNION ALL` of one `SELECT` per quarter, because native `UNPIVOT` is missing in PostgreSQL and differs in the others. (E-unpivot)
