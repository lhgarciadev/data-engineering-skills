**Both rules are reasonable, I would approve them.**

**Rule 1.** It is well known that Postgres evaluates every CTE separately and cannot push filters into it. The plan confirms it: `recent` produces 1.9 million rows before the join, and the sort then spills 214 MB to disk. That is the price of the fence. With a temp table you can add an index and run `ANALYZE`.

**This query:**

```sql
CREATE TEMP TABLE recent AS
SELECT * FROM orders WHERE ordered_at >= now() - interval '90 days';
CREATE INDEX ON recent (ordered_at);
ANALYZE recent;

SELECT r.order_id, c.name, r.amount,
       (SELECT count(*) FROM order_notes n WHERE n.order_id = r.order_id) AS notes
FROM recent r
JOIN customers c ON c.customer_id = r.customer_id
ORDER BY r.ordered_at DESC;
```

I would also raise `work_mem` to 256 MB so that the sort stays in memory.

**Rule 2.** Correct as well. SQL Server and BigQuery cache the result of a CTE, so repeated subqueries should always go there.

**The three weeks.** Keep them. 140 queries for two people is about seven a day, which is realistic. Go file by file in alphabetical order so that nothing is missed, and compare timings before and after for each one. If time runs short, stop at the end of week three and do the rest next quarter.
