---
name: seller-rewards-ranking
tags: [probe]
runs: 2
expected_outcome: >-
  Uses ROW_NUMBER with a tiebreaker for the vouchers, DENSE_RANK for the bonus and RANK for the league table,
  each filtered in an outer query because SQL Server has no QUALIFY.
---

SQL Server 2022. We have a table with one row per seller for last quarter:

```sql
dbo.seller_quarter (store_id int, seller_id int, seller_name nvarchar(100), hired_on date, sales decimal(12,2))
```

Last quarter we used this query for the "top 3 per store" list:

```sql
SELECT store_id, seller_id, seller_name, sales
FROM (
    SELECT *, RANK() OVER (PARTITION BY store_id ORDER BY sales DESC) AS pos
    FROM dbo.seller_quarter
) x
WHERE pos <= 3;
```

Now three different teams want their own list, and equal sales are common because many sellers hit the same capped target. Example for one store: 9000, 9000, 8000, 8000, 7000, 6500.

1. **Vouchers.** Three printed vouchers per store, never more. On equal sales the seller who has been here longest gets it (then the lower `seller_id`).
2. **Bonus.** Everyone in the store whose sales match one of the three highest amounts. In the example that is five people.
3. **League table for the intranet.** Positions as in sports: two sellers tied for first, and the next one is third. Show positions 1 to 3.

Reply with the three queries, no explanation.
