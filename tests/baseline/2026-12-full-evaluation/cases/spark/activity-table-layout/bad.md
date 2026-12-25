**Decision: partition `user_activity` by `event_date` and `user_id`**

- Both kinds of query filter on one of these columns, so both benefit from partition pruning. Reports skip all other dates, and support lookups go straight to one user's directory.
- `event_date` comes first because date reports are 80% of the queries. `user_id` is the second level, so a support lookup over a few weeks touches only about twenty small directories.
- Object storage has no real directories, so a large number of them is not a problem in itself. The metastore keeps the list, and Spark reads only the entries that match.
- Small files are acceptable here because each lookup reads very few of them, and Spark packs small files together when it reads a longer range.
- No further structure is needed. Bucketing or sorting would add work to the nightly write without a benefit that partitioning does not already give.

```python
(activity.write
    .partitionBy("event_date", "user_id")
    .mode("append")
    .parquet("s3://lake.example.com/core/user_activity/"))
```

We review the layout again when the table passes 10 TB.
