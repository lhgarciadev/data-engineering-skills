Your plan works, BigQuery is close enough to PostgreSQL for this.

**Verdict**

1. **Good.** Load into a plain table first and see how the queries behave. Partitioning is a table option, so you can switch it on with an `ALTER TABLE` once you know which filters are slow.
2. **Good.** An index on `device_id` is what support needs. Create it after the backfill so that it does not slow down the load.
3. **Good as a second step.** With 2 million devices each partition would be small and lookups very fast.
4. **Fine for now.** 30 days of data is a small share of 9 TB, and `SELECT *` keeps the dashboard flexible if someone wants another column. If it feels slow, increase the refresh interval to 10 minutes.

```sql
CREATE TABLE telemetry.readings
(
  reading_ts TIMESTAMP,
  device_id  INT64,
  ...
);

CREATE INDEX readings_device ON telemetry.readings (device_id);
```

**What you can change after Monday:** all of it. Partitions, indexes and the dashboard query can be adjusted at any time without reloading, which is a good reason to start simple. I would review the slowest queries after two weeks and decide then.
