`jobs/impressions_enriched.py`:

```python
from pyspark.sql import SparkSession, functions as F
from pyspark.sql.types import StructType, StructField, StringType, TimestampType

spark = SparkSession.builder.appName("impressions_enriched").getOrCreate()

KAFKA = "kafka-1.example.com:9092"
CHECKPOINTS = "s3://lake-example/checkpoints"


def read_topic(topic, schema):
    return (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", KAFKA)
        .option("subscribe", topic)
        .option("startingOffsets", "latest")
        .load()
        .select(F.from_json(F.col("value").cast("string"), schema).alias("r"))
        .select("r.*")
    )


impression_schema = StructType([
    StructField("impression_id", StringType()),
    StructField("campaign_id", StringType()),
    StructField("placement", StringType()),
    StructField("impression_time", TimestampType()),
])

click_schema = StructType([
    StructField("click_id", StringType()),
    StructField("impression_id", StringType()),
    StructField("click_time", TimestampType()),
])

impressions = read_topic("ads.impressions", impression_schema)
clicks = read_topic("ads.clicks", click_schema)

campaigns = spark.read.table("dim.campaigns").select("campaign_id", "advertiser_id", "campaign_name")

enriched = impressions.join(F.broadcast(campaigns), "campaign_id", "inner")

attributed = (
    clicks.join(enriched, "impression_id", "inner")
    .where(F.col("click_time").between(
        F.col("impression_time"), F.col("impression_time") + F.expr("INTERVAL 30 MINUTES")))
    .select("click_id", "click_time", "impression_id", "impression_time",
            "campaign_id", "advertiser_id", "placement")
)

(
    enriched.writeStream.format("delta")
    .option("checkpointLocation", f"{CHECKPOINTS}/impressions_enriched")
    .trigger(processingTime="1 minute")
    .toTable("silver.impressions_enriched")
)

(
    attributed.writeStream.format("delta")
    .option("checkpointLocation", f"{CHECKPOINTS}/attributed_clicks")
    .trigger(processingTime="1 minute")
    .toTable("silver.attributed_clicks")
)

spark.streams.awaitAnyTermination()
```

The click-to-impression join is an inner join on `impression_id`, the same shape as the campaign join, and the 30-minute attribution rule is applied right after it. Each output has its own checkpoint, so the existing `impressions_enriched` query is unaffected; the new query starts from the latest offsets on both topics, so clicks on impressions served before the deploy are not attributed.
