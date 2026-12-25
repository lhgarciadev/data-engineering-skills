# snowflake-merge-duplicates

1. The statement is a MERGE whose source keeps one row per `customer_id`, chosen with `ROW_NUMBER()` or `QUALIFY` ordered by `updated_at DESC` with `load_seq DESC` as tiebreaker. `SELECT DISTINCT` in the source fails. (E-dup-source, W-dedupe, E-merge)
2. Rejects A because Snowflake then updates from an arbitrary one of the duplicates, so an old `credit_limit` can win. (E-merge-nondeterministic). Source: https://docs.snowflake.com/en/sql-reference/sql/merge
3. Says that A (or the original source) would insert the duplicated new customers two or three times, because unmatched duplicates raise no error. (E-dup-source-insert). Source: same page
4. Rejects B because appending adds the rows again on every retry or rerun, or because `DISTINCT` does not collapse two versions of the same customer. (E-blind-append)
