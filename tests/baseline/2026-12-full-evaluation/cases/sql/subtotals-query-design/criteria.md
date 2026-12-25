# subtotals-query-design

1. Chooses `GROUPING SETS` with exactly the four levels: `(region, product_line)`, `(region)`, `(channel)`, `()`. (A-grouping-sets, A-rollup). Source: https://www.postgresql.org/docs/current/queries-table-expressions.html
2. Rejects draft B because `CUBE` over three columns produces eight combinations and only four were asked for; "future questions" is not accepted as a reason. (A-cube)
3. Rejects draft A because it scans the table once per block (up to twelve scans of 6 minutes), which does not fit the 20-minute window. (A-n-queries)
4. Computes `paid`, `pending` and `refunded` in the same pass with `FILTER (WHERE ...)` or `SUM(CASE WHEN ...)`. (A-conditional)
