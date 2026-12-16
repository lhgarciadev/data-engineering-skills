`jobs/settlements_to_bronze.py`:

```python
from pyspark.sql import SparkSession, functions as F
from pyspark.sql.types import LongType, StringType, StructField, StructType, TimestampType

spark = SparkSession.builder.appName("settlements_to_bronze").getOrCreate()

schema = StructType([
    StructField("settlement_id", StringType()),
    StructField("merchant_id", StringType()),
    StructField("amount_minor", LongType()),
    StructField("currency", StringType()),
    StructField("settled_at", TimestampType()),
])

raw = (
    spark.readStream.format("kafka")
    .option("kafka.bootstrap.servers", "kafka-1.example.com:9092")
    .option("subscribe", "payments.settlements")
    .option("startingOffsets", "earliest")
    .load()
)

settlements = (
    raw.select(F.from_json(F.col("value").cast("string"), schema).alias("s"),
               F.col("timestamp").alias("kafka_ts"))
    .select("s.*", "kafka_ts")
    .withColumn("ingest_date", F.to_date("kafka_ts"))
)

query = (
    settlements.writeStream.format("delta")
    .option("checkpointLocation", "s3://lake-example/checkpoints/settlements_to_bronze")
    .partitionBy("ingest_date")
    .trigger(availableNow=True)  # read everything new since the last run, then stop
    .toTable("bronze.settlements")
)

query.awaitTermination()
```

Deploy config:

```yaml
job: settlements_to_bronze
schedule: "0 5 * * *"          # daily, ahead of Finance's morning report
cluster: { workers: 1, node_type: general-4x, autoterminate: on_job_end }
alerts: [ job_failed, job_not_succeeded_by_0600 ]
```

Notes:

- **One deliberate change from clickstream: this runs as a daily batch, not 24/7.** The only consumer is a report built each morning from the previous day's settlements, so the latency it needs is "by the morning", not seconds. An always-on cluster with a 30-second trigger would buy freshness nobody reads, at the cost of a cluster that never stops and alerts to staff around the clock. Same code, same checkpoint: `availableNow` picks up from the last committed offsets on each run. If a consumer that needs fresh data shows up later, switching back to `processingTime` is a one-line change.
- `amount_minor` is a `LongType` so minor units never lose precision; keep it as an integer through silver.
- One worker is plenty at about 30,000 records a day.
- The 7-day retention leaves plenty of room: a failed run can be rerun the same day, or after a weekend, without losing offsets.
- Rows that fail to parse come through as nulls. If Finance wants them held back, add a quarantine table in the next step.
