Here is the updated statement query. The new column follows `revenue_mtd`: a windowed `SUM` partitioned by account and ordered by posting date, so it resets for each account and accumulates from the first line of the period.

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
        ORDER BY e.posted_on
    ) AS period_running_total
FROM ledger_entries AS e
WHERE e.account_id = :account_id
  AND e.posted_on >= :period_start
  AND e.posted_on <  :period_end
ORDER BY e.posted_on, e.entry_id;
```

Notes:

- **Period-only sum:** the window runs after the `WHERE`, so it only sees lines inside `[:period_start, :period_end)`. It starts at zero for the period, and finance adds the opening balance on top as agreed.
- **Partition by account:** the query filters to a single account today, so `PARTITION BY e.account_id` makes no difference to the result. It keeps the column correct if the statement is ever run for several accounts at once.
- **Stable line order:** I added `e.entry_id` to the final `ORDER BY` so lines booked on the same day always print in the same order. Before, their order between runs was not guaranteed.
- **Index:** the existing `(account_id, posted_on)` index still serves the filter, and the window sorts only one account's lines for one period, so no new index is needed.
- **Check on the November sample:** the last line should come out at 0.00. That matches the account being settled at month end.
