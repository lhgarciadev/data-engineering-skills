---
name: mysql-dimension-port
tags: [probe]
runs: 2
expected_outcome: >-
  Ports the script to valid MySQL 8.4: the close step uses UPDATE ... JOIN with <=>, staging is deduplicated,
  the contacts upsert uses ON DUPLICATE KEY UPDATE, TRUNCATE leaves the transaction, and FILTER and GROUPING
  SETS become CASE and UNION ALL.
---

A subsidiary runs our supplier load on MySQL 8.4 instead of PostgreSQL. Please port this script. `dim_supplier` keeps history (`supplier_sk` is auto-generated), `dim_contact` keeps only the latest values (primary key `contact_id`).

```sql
BEGIN;

UPDATE dim_supplier
SET end_date = CURRENT_DATE, is_current = false
WHERE is_current
  AND supplier_id IN (
    SELECT s.supplier_id
    FROM stg_supplier s
    JOIN dim_supplier d ON d.supplier_id = s.supplier_id AND d.is_current
    WHERE s.payment_terms IS DISTINCT FROM d.payment_terms
       OR s.country       IS DISTINCT FROM d.country);

INSERT INTO dim_supplier (supplier_id, payment_terms, country, start_date, end_date, is_current)
SELECT s.supplier_id, s.payment_terms, s.country, CURRENT_DATE, NULL, true
FROM stg_supplier s
WHERE NOT EXISTS (SELECT 1 FROM dim_supplier d WHERE d.supplier_id = s.supplier_id AND d.is_current);

MERGE INTO dim_contact t USING stg_contact s ON t.contact_id = s.contact_id
WHEN MATCHED THEN UPDATE SET email = s.email, phone = s.phone
WHEN NOT MATCHED THEN INSERT (contact_id, email, phone) VALUES (s.contact_id, s.email, s.phone);

TRUNCATE TABLE stg_supplier;
TRUNCATE TABLE stg_contact;

COMMIT;

SELECT country, payment_terms, count(*) AS suppliers,
       count(*) FILTER (WHERE start_date = CURRENT_DATE) AS changed_today
FROM dim_supplier WHERE is_current
GROUP BY GROUPING SETS ((country, payment_terms), (country), (payment_terms), ());
```

Differences on their side: `payment_terms` is often empty (NULL), and their export sometimes sends the same supplier twice in one file, with a different `exported_at` (a column in `stg_supplier`). `stg_contact` has no duplicates (primary key `contact_id`); on their side another table, `stg_contact_tag`, has a foreign key to it and is emptied by its own job earlier in the night. If anything fails halfway, the staging rows must still be there for the rerun.

Reply with the MySQL script only.
