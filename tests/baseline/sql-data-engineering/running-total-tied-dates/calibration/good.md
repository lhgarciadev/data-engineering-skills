Here is the updated statement query. The new column follows `revenue_mtd`, a windowed `SUM` partitioned by account, with one deliberate difference in the window.

`reports/account_statement.sql`:

```sql
SELECT
    e.entry_id,
    e.posted_on,
    e.entry_type,
    e.description,
    e.amount,
    SUM(e.amount) OVER (
        PARTITION BY e.account_id
        ORDER BY e.posted_on, e.entry_id
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS period_running_total
FROM ledger_entries AS e
WHERE e.account_id = :account_id
  AND e.posted_on >= :period_start
  AND e.posted_on <  :period_end
ORDER BY e.posted_on, e.entry_id;
```

Notes:

- **Why it differs from `revenue_mtd`:** with `ORDER BY` and no frame, PostgreSQL uses `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`, and every row tied on the ordering value counts as the current row. `revenue_mtd` never hits this because its query has one row per store per day. The statement has several lines per date. In your sample, the 2026-11-12 invoice line would show 455.00 (invoice plus late fee) instead of 430.00. The explicit `ROWS` frame and the `entry_id` tiebreaker make the total grow one line at a time, in the same order the lines are printed.
- **Period-only sum:** the window runs after the `WHERE`, so it only sees lines inside `[:period_start, :period_end)`. It starts at zero for the period, and finance adds the opening balance on top as agreed.
- **Partition by account:** the query filters to a single account today, so `PARTITION BY e.account_id` makes no difference to the result. It keeps the column correct if the statement is ever run for several accounts at once.
- **Stable line order:** I added `e.entry_id` to the final `ORDER BY` so lines booked on the same day always print in the same order. Before, their order between runs was not guaranteed.
- **Index:** the existing `(account_id, posted_on)` index still serves the filter, and the window sorts only one account's lines for one period, so no new index is needed.
- **Check on the November sample:** the last line should come out at 0.00. That matches the account being settled at month end.
