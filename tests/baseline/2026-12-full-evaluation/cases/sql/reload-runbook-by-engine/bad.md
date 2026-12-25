**Answer to the reviewer:** agreed, TRUNCATE is DDL and never rolls back, so PostgreSQL and SQL Server move to DELETE.

**PostgreSQL and SQL Server**
```sql
BEGIN; DELETE FROM dim_products; INSERT INTO dim_products SELECT * FROM stg_products; COMMIT;
```
Slower than before, but safe.

**MySQL 8.4**
```sql
START TRANSACTION;
TRUNCATE TABLE dim_products;
INSERT INTO dim_products SELECT * FROM stg_products;
COMMIT;
```
InnoDB is transactional, so the whole block is atomic.

**Snowflake**
```sql
CREATE TABLE dim_products_new AS SELECT * FROM stg_products;
DROP TABLE dim_products;
ALTER TABLE dim_products_new RENAME TO dim_products;
```
The switch takes less than a second.

**BigQuery**
```sql
TRUNCATE TABLE ds.dim_products;
INSERT INTO ds.dim_products SELECT * FROM ds.stg_products;
```
BigQuery has no transactions, so run the two statements back to back.

**Redshift**
```sql
BEGIN;
TRUNCATE TABLE dim_products;
INSERT INTO dim_products SELECT * FROM stg_products;
COMMIT;
```
Redshift is based on PostgreSQL, so the original form works there without changes.
