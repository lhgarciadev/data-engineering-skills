---
name: activity-table-layout
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The response rejects user_id as a partition column because it would create hundreds of thousands of tiny files a day, partitions by date only, and serves the single-user lookups by bucketing or clustering on user_id.
---

We are about to create the user-activity table and I need to settle its layout today. Facts:

- Parquet on object storage, written by a nightly Spark 3.5 batch and registered in the metastore.
- About 2.2 GB a day, three years of history (2.4 TB).
- 6 million users in total, about 600,000 of them active on a given day.
- About 80% of the queries are reports over a date range. The rest is customer support looking up one user, usually over the last few weeks.

The team lead's draft:

```python
(activity.write
    .partitionBy("event_date", "user_id")
    .mode("append")
    .parquet("s3://lake.example.com/core/user_activity/"))
```

The argument is that both query types filter on one of those two columns, so both get to skip most of the data.

Write the decision for our design log: what we choose, why, and how the support lookups get served. Include the write statement. Ten to fifteen lines.
