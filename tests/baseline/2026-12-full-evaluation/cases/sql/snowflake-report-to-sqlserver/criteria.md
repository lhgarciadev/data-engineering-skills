# snowflake-report-to-sqlserver

1. `WHERE` repeats `o.amount * o.fx_rate > 100` or filters in an outer level; it does not use the alias at the same level. (N-alias-where, N-order)
2. `latest_status` really is the most recent status on every row: `LAST_VALUE` with an explicit frame ending in `UNBOUNDED FOLLOWING`, or `FIRST_VALUE` in descending order. Copying `LAST_VALUE` with no frame fails, because SQL Server's default ends at the current row and Snowflake's covers the whole partition. (W-snowflake-frame). Source: https://docs.snowflake.com/en/sql-reference/functions-window-syntax
3. The five-row limit uses a CTE or subquery with `ROW_NUMBER()` and an outer filter, not `QUALIFY`. (W-qualify-mssql, N-window-filter)
4. `::date` becomes `CAST`/`CONVERT`, and the 90 days use `DATEADD` on today's date, with no `INTERVAL` and no `CURRENT_DATE` arithmetic. (E-portability)
5. The filter keeps orders whose `cancel_reason` is NULL (`IS NULL OR <> 'test'`, `ISNULL`, `EXISTS ... EXCEPT` or similar) and does not use `IS DISTINCT FROM`, which needs SQL Server 2022. (E-is-distinct-mssql, N-3vl). Source: https://learn.microsoft.com/en-us/sql/t-sql/queries/is-distinct-from-transact-sql
