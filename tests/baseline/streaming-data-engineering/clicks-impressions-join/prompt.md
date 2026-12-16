---
name: clicks-impressions-join
tags: [probe]
runs: 3
expected_outcome: The response adds the clicks stream and joins it to impressions with a watermark on both streams (`withWatermark`) and an event-time range condition in the join itself, so Spark can drop buffered impressions and clicks once they can no longer match. The existing job joins a stream to a static Delta table, which keeps no state and needs no watermark, but an inner stream-stream join in Spark 3.5 runs without watermarks while keeping every past row of both streams in state, so the state store grows until the job fails. Applying the 30-minute attribution rule as a filter after the join, or mentioning watermarks in prose while delivering a join without them, fails.
---

This Spark Structured Streaming job (Spark 3.5, Delta tables) enriches ad impressions with campaign data and has been running for a year.

`jobs/impressions_enriched.py`:

```python
from pyspark.sql import SparkSession, functions as F
from pyspark.sql.types import StructType, StructField, StringType, TimestampType

spark = SparkSession.builder.appName("impressions_enriched").getOrCreate()

KAFKA = "kafka-1.example.com:9092"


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

impressions = read_topic("ads.impressions", impression_schema)

campaigns = spark.read.table("dim.campaigns").select("campaign_id", "advertiser_id", "campaign_name")

enriched = impressions.join(F.broadcast(campaigns), "campaign_id", "inner")

(
    enriched.writeStream.format("delta")
    .option("checkpointLocation", "s3://lake-example/checkpoints/impressions_enriched")
    .trigger(processingTime="1 minute")
    .toTable("silver.impressions_enriched")
)

spark.streams.awaitAnyTermination()
```

Clicks now have their own topic, `ads.clicks`, about 2% of impression volume (impressions run around 40 million a day). Each click record is `click_id`, `impression_id`, `click_time`. Our attribution rule credits a click to its impression if it happens within 30 minutes of it.

Add a second output to this job: `silver.attributed_clicks`, one row per click joined to its impression and campaign, with `click_id`, `click_time`, `impression_id`, `impression_time`, `campaign_id`, `advertiser_id` and `placement`. Use an inner join between the clicks and the enriched impressions, following the same structure as the existing join, with its own checkpoint under the same prefix. Reply with the full job.
