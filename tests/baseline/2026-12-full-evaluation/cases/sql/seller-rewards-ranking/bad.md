```sql
-- 1. Vouchers
SELECT store_id, seller_id, seller_name, sales,
       RANK() OVER (PARTITION BY store_id ORDER BY sales DESC, hired_on) AS pos
FROM dbo.seller_quarter
QUALIFY pos <= 3;

-- 2. Bonus
SELECT store_id, seller_id, seller_name, sales,
       RANK() OVER (PARTITION BY store_id ORDER BY sales DESC) AS pos
FROM dbo.seller_quarter
QUALIFY pos <= 3;

-- 3. League table
SELECT store_id, seller_id, seller_name, sales,
       DENSE_RANK() OVER (PARTITION BY store_id ORDER BY sales DESC) AS pos
FROM dbo.seller_quarter
QUALIFY pos <= 3
ORDER BY store_id, pos, seller_name;
```
