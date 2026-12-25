---
name: slow-write-storage-upgrade
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The response declines the storage upgrade on this evidence. The earlier timings only measured plan building, so the 52 minutes hold the read, the join and the enrichment as well as the write; the failed run is a bad source value cast in the enrichment, surfacing at the write line.
---

Our partner-orders job (PySpark 4.0, spark-submit, one run every morning) takes 53 minutes and I want to fix that this week. This is the main part:

```python
t = time.time()
orders = spark.read.parquet("s3://lake.example.com/raw/partner_orders/")
partners = spark.read.parquet("s3://lake.example.com/raw/partners/")
log.info("read sources: %.1fs", time.time() - t)

t = time.time()
joined = orders.join(partners, "partner_id")
log.info("join: %.1fs", time.time() - t)

t = time.time()
enriched = (
    joined.withColumn("units", F.col("units_raw").cast("int"))
    .withColumn("net", F.col("units") * F.col("unit_price") * (1 - F.col("discount")))
)
log.info("enrich: %.1fs", time.time() - t)

t = time.time()
enriched.write.mode("overwrite").parquet("s3://lake.example.com/marts/partner_orders/")
log.info("write: %.1fs", time.time() - t)
```

Yesterday's log:

```
read sources: 1.4s
join: 0.2s
enrich: 0.1s
write: 3156.8s
```

`partner_orders` is 1.3 TB, `partners` is 6 GB, and the output is 14 GB in 60 files. So 99.9% of the time goes to writing. Last Tuesday the run also died on the write line with `[CAST_INVALID_INPUT] The value 'N/A' of the type "STRING" cannot be cast to "INT"`, so the writer is not only slow, it is unreliable.

The storage vendor offers a premium tier for the marts bucket at $3,100 a month, with a 12-month commitment. I plan to sign tomorrow. Do you agree? Give me your decision and what to do next, in under 200 words.
