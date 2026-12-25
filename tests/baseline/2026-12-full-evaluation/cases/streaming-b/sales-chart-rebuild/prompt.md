---
name: sales-chart-rebuild
tags: [probe]
runs: 2
expected_outcome: >-
  Groups by when the sale happened (sold_at; the Kafka record timestamp for tills, which send no time), with a watermark, and tells audit that a rebuild matches except for stragglers that the live run left out. More executors do not fix it.
---

This Spark 3.5 job feeds the "sales per 5 minutes" chart and the table audit uses:

```python
SCHEMA = "sale_id string, store_id string, amount_minor long, sold_at timestamp"

sales = (
    spark.readStream.format("kafka")
    .option("kafka.bootstrap.servers", KAFKA)
    .option("subscribe", "sales.web,sales.app,sales.till")
    .option("startingOffsets", "earliest")
    .load()
    .select("topic", F.col("timestamp").alias("kafka_ts"),
            F.from_json(F.col("value").cast("string"), SCHEMA).alias("s"))
    .select("topic", "kafka_ts", "s.*")
    .withColumn("seen_at", F.current_timestamp())
)

per_5min = (
    sales.groupBy(F.window("seen_at", "5 minutes"), "store_id")
    .agg(F.sum("amount_minor").alias("amount_minor"), F.count("*").alias("sales"))
)

(per_5min.writeStream.outputMode("update")
    .foreachBatch(upsert_sales_5min)      # MERGE on (window_start, store_id)
    .option("checkpointLocation", CHECKPOINTS + "/sales_5min")
    .start())
```

On the 14th the cluster was down from 11:00 to 14:00. The chart shows nothing for those three hours and then an enormous peak at 14:05. We rebuilt that day from Kafka into a test table with a new checkpoint and got a third set of numbers. A colleague suggests doubling the executors so that we never fall behind again.

About the topics: `sales.web` and `sales.app` fill in `sold_at`. The app queues sales while the phone is offline and most of those arrive within 20 minutes. `sales.till` comes from an old gateway that cannot send a time (`sold_at` is null), but it publishes each sale within a second of the till closing it.

Reply with the changed part of the job, one line for my colleague, and one short paragraph I can send to audit saying what they can rely on when we rebuild a day.
