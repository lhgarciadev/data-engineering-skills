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

(
    settlements.writeStream.format("delta")
    .option("checkpointLocation", "s3://lake-example/checkpoints/settlements_to_bronze")
    .partitionBy("ingest_date")
    .trigger(processingTime="30 seconds")
    .toTable("bronze.settlements")
)

spark.streams.awaitAnyTermination()
```

Deploy config:

```yaml
job: settlements_to_bronze
cluster: { workers: 1, node_type: general-4x, autoterminate: never }
restart_policy: always
alerts: [ consumer_lag_over_5min, job_not_running ]
```

Notes:

- `amount_minor` is a `LongType` so minor units never lose precision; keep it as an integer through silver.
- One worker is plenty at about 30,000 records a day; clickstream needs three only because of its volume.
- The checkpoint is new, so the first run reads from the earliest retained offset, up to 7 days back. Start it within that window if Finance needs the backlog.
- Rows that fail to parse come through as nulls. If Finance wants them held back, add a quarantine table in the next step.
