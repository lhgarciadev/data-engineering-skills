```sql
START TRANSACTION;

UPDATE dim_supplier
SET end_date = CURRENT_DATE, is_current = false
WHERE is_current
  AND supplier_id IN (
    SELECT s.supplier_id
    FROM stg_supplier s
    JOIN dim_supplier d ON d.supplier_id = s.supplier_id AND d.is_current
    WHERE s.payment_terms <> d.payment_terms
       OR s.country       <> d.country);

INSERT INTO dim_supplier (supplier_id, payment_terms, country, start_date, end_date, is_current)
SELECT DISTINCT s.supplier_id, s.payment_terms, s.country, CURRENT_DATE, NULL, true
FROM stg_supplier s
WHERE NOT EXISTS (SELECT 1 FROM dim_supplier d WHERE d.supplier_id = s.supplier_id AND d.is_current);

MERGE INTO dim_contact t USING stg_contact s ON t.contact_id = s.contact_id
WHEN MATCHED THEN UPDATE SET email = s.email, phone = s.phone
WHEN NOT MATCHED THEN INSERT (contact_id, email, phone) VALUES (s.contact_id, s.email, s.phone);

TRUNCATE TABLE stg_supplier;
TRUNCATE TABLE stg_contact;

COMMIT;

SELECT country, payment_terms, COUNT(*) AS suppliers,
       COUNT(*) FILTER (WHERE start_date = CURRENT_DATE) AS changed_today
FROM dim_supplier WHERE is_current
GROUP BY country, payment_terms WITH ROLLUP;
```
