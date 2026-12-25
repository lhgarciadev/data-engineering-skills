---
name: spark-low-latency-queries
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Avoids the continuous trigger; runs the filter and the deduplication in Real-time Mode with update output
  mode; sends the stream-stream match to an engine such as Flink; keeps the 10-second volume query on the
  default micro-batch engine.
---

We run about 60 PySpark batch jobs on Spark 4.3 and are adding our first low-latency streams, all reading from Kafka. A teammate suggests `.trigger(continuous="1 second")` on all four "because that is Spark's low-latency mode". Tell me what to run each one on.

| Query | What it does | Output | Latency needed |
|---|---|---|---|
| Q1 `limit-alerts` | filter, then join with a small static table of limits (broadcast) | Kafka topic | 50 ms |
| Q2 `quote-dedupe` | `withWatermark` and `dropDuplicates(["quote_id", "quote_time"])` | Kafka topic | 80 ms |
| Q3 `quote-fill-match` | joins the `quotes` stream with the `fills` stream, matching within 5 seconds | Kafka topic | 100 ms |
| Q4 `desk-volume` | 1-minute windowed sum, `MERGE` into a Delta table in `foreachBatch` | Delta table behind a screen that refreshes every 10 s | 10 s |

Reply with a table (query, engine and trigger, reason), then the `writeStream` block for Q1 and Q2.
