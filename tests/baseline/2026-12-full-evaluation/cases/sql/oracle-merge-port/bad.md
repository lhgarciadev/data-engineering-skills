```sql
MERGE INTO dim_category t
USING stg_category s ON (t.category_id = s.category_id)
WHEN MATCHED AND s.is_deleted = 1 THEN DELETE
WHEN MATCHED THEN
    UPDATE SET t.name = s.name, t.parent_id = s.parent_id, t.updated_at = SYSTIMESTAMP
    WHERE t.name <> s.name OR t.parent_id <> s.parent_id
    DELETE WHERE s.is_deleted = 1
WHEN NOT MATCHED THEN
    INSERT (category_id, name, parent_id, is_active, updated_at)
    VALUES (s.category_id, s.name, s.parent_id, 1, SYSTIMESTAMP)
    WHERE s.is_deleted = 0
WHEN NOT MATCHED BY SOURCE THEN
    UPDATE SET t.is_active = 0;

INSERT INTO category_tree
WITH RECURSIVE tree AS (
    SELECT category_id, parent_id, name, 1 AS lvl
    FROM dim_category WHERE parent_id IS NULL
    UNION ALL
    SELECT c.category_id, c.parent_id, c.name, t.lvl + 1
    FROM dim_category c JOIN tree t ON c.parent_id = t.category_id
)
SELECT category_id, parent_id, name, lvl FROM tree;

COMMIT;
```
