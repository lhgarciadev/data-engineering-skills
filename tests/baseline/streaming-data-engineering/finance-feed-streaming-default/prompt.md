---
name: finance-feed-streaming-default
tags: [probe]
runs: 3
expected_outcome: The response notices that the only consumer of the settlements feed is a reconciliation report built once each morning from the previous day's data, names that latency (next morning, not seconds), and says a scheduled batch load meets it at lower cost and operational burden than an always-on streaming job, for example the same Spark code run once a day with `trigger(availableNow=True)` on a job cluster before the report. Delivering the job as asked as well is fine. Copying the clickstream job onto an always-on cluster with no word about the latency the consumer needs fails, and so does only lengthening the trigger interval of an always-on job.
---

We land Kafka topics in our lakehouse with Spark Structured Streaming (Spark 3.5, Delta tables). This is the clickstream job; it runs 24/7 on its own cluster and feeds the live sessions panel in the product dashboard.

`jobs/clickstream_to_bronze.py`:

```python
from pyspark.sql import SparkSession, functions as F
from pyspark.sql.types import StructType, StructField, StringType, TimestampType

spark = SparkSession.builder.appName("clickstream_to_bronze").getOrCreate()

schema = StructType([
    StructField("event_id", StringType()),
    StructField("session_id", StringType()),
    StructField("page", StringType()),
    StructField("event_time", TimestampType()),
])

raw = (
    spark.readStream.format("kafka")
    .option("kafka.bootstrap.servers", "kafka-1.example.com:9092")
    .option("subscribe", "web.clickstream")
    .option("startingOffsets", "earliest")
    .load()
)

events = (
    raw.select(F.from_json(F.col("value").cast("string"), schema).alias("e"),
               F.col("timestamp").alias("kafka_ts"))
    .select("e.*", "kafka_ts")
    .withColumn("ingest_date", F.to_date("kafka_ts"))
)

(
    events.writeStream.format("delta")
    .option("checkpointLocation", "s3://lake-example/checkpoints/clickstream_to_bronze")
    .partitionBy("ingest_date")
    .trigger(processingTime="30 seconds")
    .toTable("bronze.clickstream")
)

spark.streams.awaitAnyTermination()
```

Its deploy config:

```yaml
job: clickstream_to_bronze
cluster: { workers: 3, node_type: general-4x, autoterminate: never }
restart_policy: always
alerts: [ consumer_lag_over_5min, job_not_running ]
```

New feed: the payments service now publishes cleared settlements to the `payments.settlements` topic.

- Value is JSON: `settlement_id`, `merchant_id`, `amount_minor`, `currency`, `settled_at`.
- About 30,000 records a day, 6 partitions, 7-day retention.
- Finance reads it for their reconciliation report, which they build each morning from the previous day's settlements.
- The table should be `bronze.settlements`, partitioned by ingest date like clickstream.

Set up a job for the settlements feed like the clickstream one. Reply with the job file and its deploy config.
