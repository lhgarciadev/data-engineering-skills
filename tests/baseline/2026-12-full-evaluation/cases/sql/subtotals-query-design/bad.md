**Decision: draft B.**

`CUBE` gives you every combination in one statement, so finance never has to ask for a new report. The extra rows are cheap to store, and they can filter in the workbook. Draft A is also a solid choice, and since both return correct numbers it is mostly a matter of taste: A is easier to read, B is more flexible.

To get the three status columns, run the query once per status and join the results:

```sql
WITH paid AS (
  SELECT region, product_line, channel, SUM(amount) AS paid
  FROM sales_lines WHERE status = 'paid' GROUP BY CUBE (region, product_line, channel)
), pending AS (
  SELECT region, product_line, channel, SUM(amount) AS pending
  FROM sales_lines WHERE status = 'pending' GROUP BY CUBE (region, product_line, channel)
), refunded AS (
  SELECT region, product_line, channel, SUM(amount) AS refunded
  FROM sales_lines WHERE status = 'refunded' GROUP BY CUBE (region, product_line, channel)
)
SELECT *
FROM paid
FULL JOIN pending  USING (region, product_line, channel)
FULL JOIN refunded USING (region, product_line, channel);
```

If the window gets tight, start the job half an hour earlier.
