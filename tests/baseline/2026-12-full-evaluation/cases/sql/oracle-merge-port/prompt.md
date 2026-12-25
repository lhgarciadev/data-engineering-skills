---
name: oracle-merge-port
tags: [probe]
runs: 2
expected_outcome: >-
  Produces valid Oracle: one WHEN MATCHED and one WHEN NOT MATCHED clause, deleted rows really deleted even when
  nothing else changed, the missing-in-source step as its own statement, and a recursive WITH with a column list
  and no RECURSIVE keyword.
---

We are porting this nightly script from SQL Server to Oracle 19c. `stg_category` is a full copy of the source system, one row per `category_id`.

```sql
MERGE INTO dim_category AS t
USING stg_category AS s ON t.category_id = s.category_id
WHEN MATCHED AND s.is_deleted = 1 THEN DELETE
WHEN MATCHED AND (t.name <> s.name OR t.parent_id <> s.parent_id) THEN
    UPDATE SET name = s.name, parent_id = s.parent_id, updated_at = SYSDATETIME()
WHEN NOT MATCHED BY TARGET AND s.is_deleted = 0 THEN
    INSERT (category_id, name, parent_id, is_active, updated_at)
    VALUES (s.category_id, s.name, s.parent_id, 1, SYSDATETIME())
WHEN NOT MATCHED BY SOURCE THEN
    UPDATE SET is_active = 0;

WITH tree AS (
    SELECT category_id, parent_id, name, 1 AS lvl
    FROM dim_category WHERE parent_id IS NULL
    UNION ALL
    SELECT c.category_id, c.parent_id, c.name, t.lvl + 1
    FROM dim_category c JOIN tree t ON c.parent_id = t.category_id
)
INSERT INTO category_tree SELECT category_id, parent_id, name, lvl FROM tree;
```

Most deleted categories arrive with only the flag changed; name and parent stay the same.

Reply with the Oracle script, comments only where you had to restructure something.
