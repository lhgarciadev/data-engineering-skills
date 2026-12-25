---
name: late-rows-runbook
tags: [probe]
runs: 2
expected_outcome: >-
  Corrects the runbook: only rows within the delay are guaranteed, later ones may still count; the test is the window's end against the watermark; complete mode neither filters nor cleans; append emits after the hour plus the delay; the metric is numRowsDroppedByWatermark.
---

I'm writing the on-call page for two Spark 3.5 Structured Streaming jobs. Both read `rides` and do this:

```python
rides.withWatermark("requested_at", "10 minutes")
     .groupBy(F.window("requested_at", "1 hour"), "city").count()
```

`rides_hourly` writes with `outputMode("append")` to Delta. `rides_live` writes with `outputMode("complete")` and a `foreachBatch` that replaces a small PostgreSQL table that a panel reads; its state store has grown from 2 MB to 6 GB in the seven months it has been running.

My draft:

> **Late rides**
> 1. Any ride that arrives more than 10 minutes late is dropped by both jobs. Example: the newest `requested_at` seen so far is 14:50 and a ride with `requested_at` 14:20 comes in. It is 30 minutes late, so it is not in the 14:00 row.
> 2. The row for 14:00 to 15:00 appears in `rides_hourly` a few seconds after 15:00. If it is not there at 15:05, restart the job.
> 3. The growth of the state in `rides_live` is a leak in the state store, because the watermark removes hours older than 10 minutes. Workaround: restart it each month with a new checkpoint.
> 4. To know how many rides were left out, compare the counts with the source by hand. Spark does not report it.

Please correct whatever is wrong and send me the final text of the page, same four points, ready to paste.
