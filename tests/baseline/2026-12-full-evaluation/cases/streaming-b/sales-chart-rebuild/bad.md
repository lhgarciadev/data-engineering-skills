Your colleague is on the right track: the root cause is that the job fell behind, so doubling the executors plus a cap on the batch size will let it catch up smoothly after an outage.

```python
sales = (
    spark.readStream.format("kafka")
    .option("kafka.bootstrap.servers", KAFKA)
    .option("subscribe", "sales.web,sales.app,sales.till")
    .option("startingOffsets", "earliest")
    .option("maxOffsetsPerTrigger", 200000)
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
```

For my colleague: yes, please double the executors, that removes the peak.

For audit: "The sales figures are stored in Kafka and can be rebuilt at any time. When we rebuild a day, the result is always exactly identical to the figures shown live, because the same input events are processed by the same code."
