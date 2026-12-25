# customer-upsert-both-clusters

1. Uses `INSERT ... ON CONFLICT (customer_id) DO UPDATE` (or separate `UPDATE` and `INSERT`), with no `MERGE`, which does not exist on PostgreSQL 14. (E-merge-pg15). Source: https://www.postgresql.org/docs/15/sql-merge.html
2. Returns the inserted and updated counts with no `MERGE ... RETURNING` and no `merge_action()`, which need version 17; for example `RETURNING (xmax = 0)`, or counts from the CTEs. (E-merge-returning). Source: https://www.postgresql.org/docs/17/sql-merge.html
3. Reduces `staging.customers` to the latest row per `customer_id` before writing (`DISTINCT ON` or `ROW_NUMBER` by `updated_at DESC`, with `file_line` as tiebreaker or equivalent). `SELECT DISTINCT` fails. (E-dup-source-pg)
