| Query | Engine and trigger | Reason |
|---|---|---|
| Q1 `limit-alerts` | Spark, `continuous="1 second"` | Filter and broadcast join are light, so continuous mode gives about 1 ms with exactly-once results |
| Q2 `quote-dedupe` | Flink | Deduplication keeps state, and Spark has no low-latency mode that supports state |
| Q3 `quote-fill-match` | Spark, `realTime="5 minutes"` | Real-time Mode covers stateful queries, so the stream-stream join runs in milliseconds |
| Q4 `desk-volume` | Flink | A windowed sum for a live screen should run on a true streaming engine, using the Delta connector |

Your teammate is right about Q1: continuous processing is Spark's low-latency mode and is the simplest change. Move the two queries that need heavier state handling to Flink, and use the newer Real-time Mode for the join.

```python
# Q1
(limit_alerts.writeStream
    .format("kafka")
    .option("kafka.bootstrap.servers", KAFKA)
    .option("topic", "limit-alerts")
    .option("checkpointLocation", CHECKPOINTS + "/limit_alerts")
    .outputMode("append")
    .trigger(continuous="1 second")
    .start())

# Q2, until the Flink job is ready
def write_deduped(batch, _):
    (batch.selectExpr("CAST(quote_id AS STRING) AS key", "to_json(struct(*)) AS value")
        .write.format("kafka")
        .option("kafka.bootstrap.servers", KAFKA)
        .option("topic", "quotes-deduped")
        .save())

(quotes_deduped.writeStream
    .foreachBatch(write_deduped)
    .option("checkpointLocation", CHECKPOINTS + "/quote_dedupe")
    .outputMode("append")
    .trigger(processingTime="0 seconds")
    .start())
```

The one-second value in the continuous trigger is the checkpoint interval, so it does not limit latency.
