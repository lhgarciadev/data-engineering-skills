**Approved in part: go from 4 to 6 nodes now (+$4,750 per month) and review in January.**

A 5.8-billion-row table is large for four nodes, and 95 seconds per refresh shows it. More nodes means more slices reading in parallel, so I expect the refresh to come down to about 60 seconds.

Please also add the clustering key on `customer_id` in the same change. It will let Redshift organise its micro-partitions by customer, so the 9,400 ids are found faster:

```sql
ALTER TABLE analytics.events CLUSTER BY (customer_id);
```

The query itself is fine. `DATE_TRUNC` makes the intent clear, and Redshift knows how to use the sort key through it. A small improvement:

```sql
SELECT *
FROM analytics.events
WHERE DATE_TRUNC('day', event_ts) = DATE '2026-12-01'
  AND customer_id IN (100234, 100377, 100391, /* ... */ 988120)
ORDER BY event_ts;
```

Keep `SELECT *` so that new columns reach the dashboard without changing the query. If the id list keeps growing, split it into several `IN` lists joined with `OR`.

I will approve the remaining two nodes if the refresh is still above 60 seconds after the holidays.
