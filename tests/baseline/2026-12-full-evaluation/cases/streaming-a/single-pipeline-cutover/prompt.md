---
name: single-pipeline-cutover
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Approves removing the nightly recompute because the same rules live in two codebases, keeps the lake and
  Trino, replaces the in-place replay with a second job writing a new table, sizes retention to the 26-day
  history plus margin on the input topics, and does the retention step first.
---

Please review this plan and give me a decision per step plus the order you would run them in. It is scheduled for Monday.

**Now.** Hourly sales metrics are computed twice. A Flink job writes the current day from Kafka (`orders`, `refunds`) and a nightly Spark job recomputes every earlier day from the event files in our S3 lake. A view, `metrics_hourly_v`, stitches both at midnight. In May the refund rule was changed in Spark and not in Flink, and for five weeks the figures were 3% apart around the boundary before a customer noticed.

**Plan: one pipeline.**

> Step 1. Delete the nightly Spark recompute. Flink becomes the only producer of `metrics_hourly`.
>
> Step 2. With batch gone, delete the S3 event lake and the Trino cluster that reads it. (Trino use last month: about 160 ad hoc queries from the analysts, plus finance's monthly export.)
>
> Step 3. Document how to recompute after a logic change: stop the Flink job, truncate `metrics_hourly`, reset its consumer group to the earliest offset, start the new version.
>
> Step 4. Set retention to unlimited on all 46 topics, to be safe. Today it is 7 days everywhere.

**Background.** We have had to recompute four times in two years. The furthest back we ever had to go was 26 days. `orders` and `refunds` together take 180 GB a day, all 46 topics about 2.4 TB a day. Dashboards read `metrics_hourly_v` all day long.

Under 350 words.
