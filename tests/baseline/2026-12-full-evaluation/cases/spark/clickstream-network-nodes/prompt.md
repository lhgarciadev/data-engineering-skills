---
name: clickstream-network-nodes
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The response declines the network-optimised nodes, removes the join's shuffle by broadcasting the 35 MB table, cuts what is moved by filtering and selecting before the join, and does not salt because the tasks are even.
---

I need a second opinion before a budget meeting. Our page-engagement job (Spark 3.5) runs in 2 h 50 min and has two steps:

```python
# step 1
events = spark.table("raw.page_events").where(F.col("day") == day)      # 2.1 TB, 96 columns
pages = spark.table("ref.pages")                                        # 35 MB, about 400k rows
(events.join(pages, "page_id")
       .write.mode("overwrite").parquet(f"{TMP}/events_enriched/{day}"))

# step 2, the only reader of events_enriched
enriched = spark.read.parquet(f"{TMP}/events_enriched/{day}")
(enriched.where(~F.col("is_bot"))
         .groupBy("section", "device")
         .agg(F.sum("dwell_ms").alias("dwell_ms"), F.count("*").alias("views"))
         .write.mode("overwrite").parquet(f"{OUT}/engagement/{day}"))
```

From the Spark UI, for the join stage of step 1: `SortMergeJoin`, 1.9 TB shuffle read, 4,000 tasks, median task 3.1 min, longest task 3.5 min. `is_bot` and `dwell_ms` come from the events table, `section` from pages. Bots are 45% of the events.

The infrastructure team concludes that we are network-bound. Their proposal is to move to network-optimised nodes for $9,000 more a month, and to salt the join key so the load spreads better.

What do I say in the meeting? Give me one recommendation with the reasons, and the order in which to do things. Under 250 words.
