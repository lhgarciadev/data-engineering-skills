---
name: bigquery-events-layout
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Partitions by day on reading_ts and clusters by device_id before the backfill, since partitioning cannot be
  changed in place while clustering can; drops the index and the device partitioning; feeds the dashboard from
  an hourly aggregate.
---

We start loading `telemetry.readings` into BigQuery on Monday (on-demand pricing) and I would like the table design settled today. My background is PostgreSQL, so please check my plan.

Numbers: 9 TB of history to backfill, about 25 GB more per day, 60 columns, 2 million devices. Around 95% of the queries filter on a range of days in `reading_ts`, and about half of those also filter on one or a few `device_id` values.

> 1. Load the history into a plain table first. If queries are slow, we add partitions later, it is only a table option.
> 2. Add a secondary index on `device_id`, since support looks up single devices all day.
> 3. If the index is not enough, partition by `device_id`.
> 4. The operations dashboard shows hourly averages of 3 columns for the last 30 days. It refreshes every 5 minutes with `SELECT * FROM telemetry.readings WHERE ...` and averages in the BI tool.

Give me the final `CREATE TABLE` options, a verdict on each point, and tell me which decisions I can still change after Monday without reloading. Under 300 words.
