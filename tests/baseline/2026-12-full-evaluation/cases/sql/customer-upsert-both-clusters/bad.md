```sql
-- Works on PostgreSQL 14 and later
WITH m AS (
    MERGE INTO crm.customers AS t
    USING (SELECT DISTINCT customer_id, email, city, updated_at FROM staging.customers) AS s
       ON t.customer_id = s.customer_id
    WHEN MATCHED AND (t.email, t.city) IS DISTINCT FROM (s.email, s.city) THEN UPDATE SET
        email = s.email, city = s.city, updated_at = s.updated_at
    WHEN NOT MATCHED THEN INSERT (customer_id, email, city, updated_at)
        VALUES (s.customer_id, s.email, s.city, s.updated_at)
    RETURNING merge_action() AS action
)
SELECT sum(CASE WHEN action = 'INSERT' THEN 1 ELSE 0 END) AS inserted,
       sum(CASE WHEN action = 'UPDATE' THEN 1 ELSE 0 END) AS updated
FROM m;
```
