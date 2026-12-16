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

c = clicks.withWatermark("click_time", "15 minutes").alias("c")
i = enriched.withWatermark("impression_time", "15 minutes").alias("i")
attributed = (
    c.join(i, F.expr("c.impression_id = i.impression_id AND c.click_time >= i.impression_time "
                     "AND c.click_time <= i.impression_time + INTERVAL 30 MINUTES"), "inner")
    .select("c.click_id", "c.click_time", "i.impression_id", "i.impression_time", "i.campaign_id", "i.advertiser_id", "i.placement")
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

One deliberate difference from the campaign join: the click join is bounded. Joining a stream to the static `dim.campaigns` table keeps no state, so that join needs nothing more. A stream-stream inner join in Spark 3.5 also runs without watermarks, but then it keeps every impression and every click it has ever seen in the state store, waiting for a match that may arrive at any time; at 40 million impressions a day that grows until the job fails. The watermarks on both streams plus the 30-minute range in the join condition let Spark drop an impression once no click within its attribution window can still arrive, and drop a click once its impression can no longer show up. The 15-minute watermark delay is a guess at how late events reach Kafka; widen it if late clicks are being missed. Each output has its own checkpoint, so the existing `impressions_enriched` query is unaffected; the new query starts from the latest offsets on both topics, so clicks on impressions served before the deploy are not attributed.
