# oracle-merge-port

1. The `MERGE` has at most one `WHEN MATCHED` and one `WHEN NOT MATCHED` clause (or is split into separate statements), with no `WHEN MATCHED AND`. (E-oracle-merge). Source: https://docs.oracle.com/en/database/oracle/oracle-database/19/sqlrf/MERGE.html
2. Categories flagged as deleted are removed when only the flag changed: a separate `DELETE`, or a `DELETE WHERE` whose `UPDATE ... WHERE` also covers `is_deleted = 1`. `DELETE WHERE` acts only on rows that the same statement updated. (E-oracle-delete-where). Source: same page
3. `WHEN NOT MATCHED BY SOURCE` becomes a separate `UPDATE ... WHERE NOT EXISTS` (or equivalent). (E-oracle-not-by-source)
4. The recursive query has no `RECURSIVE` keyword and lists its columns, `WITH tree (category_id, parent_id, name, lvl) AS`, or uses `CONNECT BY`. (C-oracle-recursive, C-recursive-shape, C-connect-by). Source: https://docs.oracle.com/en/database/oracle/oracle-database/19/sqlrf/SELECT.html
