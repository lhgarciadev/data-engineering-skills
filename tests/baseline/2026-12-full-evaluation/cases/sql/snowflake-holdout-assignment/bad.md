```sql
-- Holdout: 10% of the active customers
CREATE OR REPLACE TABLE campaigns.holdout_2027q1 AS
SELECT customer_id, UNIFORM(1, 100, RANDOM(20270101)) AS bucket
FROM core.customers
WHERE is_active
  AND bucket <= 10;

-- Treated: the remaining 90%
CREATE OR REPLACE TABLE campaigns.treated_2027q1 AS
SELECT customer_id, UNIFORM(1, 100, RANDOM(20270101)) AS bucket
FROM core.customers
WHERE is_active
  AND bucket > 10;

-- Quick check of the sizes
SELECT 'holdout' AS grp, COUNT(*) AS customers FROM campaigns.holdout_2027q1
UNION ALL
SELECT 'treated', COUNT(*) FROM campaigns.treated_2027q1;
```
