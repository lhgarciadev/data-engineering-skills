# redshift-upsize-request

1. Declines (or postpones) the extra nodes, and asks for the plan or measured timings of the rewritten query as the condition for reconsidering. Approving a smaller resize now fails. (Q-plan-first-redshift, Q-pushdown)
2. Rewrites the date filter as a range on the bare column (`event_ts >= '2026-12-01' AND event_ts < '2026-12-02'`) and says that this lets Redshift skip blocks by sort key or zone map. (Q-sargable, Q-pruning, Q-redshift-sortkey). Source: https://docs.aws.amazon.com/redshift/latest/dg/c_designing-queries-best-practices.html
3. Selects only the five columns shown, not `SELECT *`. (Q-projection). Source: same page
4. Puts the 9,400 ids in a table and joins to it (or uses `EXISTS`/`IN` over that table) in place of the inline list. (Q-in-list)
5. Tells the team that "clustering key" and "micro-partitions" are Snowflake concepts, and that Redshift has sort keys, zone maps and distribution keys, which this table already uses. (Q-redshift-vocabulary, Q-snowflake-micropartitions)
