---
name: repartition-key-straggler
tags: [probe]
runs: 2
expected_outcome: >-
  The response does not deliver a larger count on the same key, because all rows of one merchant go to one partition whatever the count is, and switches to a repartition without a column since the enrichment works row by row.
---

The enrichment step in our card-payments job has one task that takes 52 minutes while the other 199 finish in about 2. `M-100482` is a marketplace and has 38% of the day's 900 million rows. The code (PySpark 3.5):

```python
def enrich(df: DataFrame) -> DataFrame:
    """Add risk features to each payment. Works on one payment at a time."""
    return (
        df.repartition(200, "merchant_id")
        .mapInPandas(add_risk_features, schema=ENRICHED_SCHEMA)
    )


def run(spark: SparkSession, day: str) -> None:
    payments = spark.read.parquet(f"{RAW}/day={day}")
    enrich(payments).write.mode("overwrite").parquet(f"{ENRICHED}/day={day}")
```

`add_risk_features` looks only at the columns of the row it is given. We have 400 cores, so I want to go to 1000 partitions to break up that big one. Make the change and reply with the updated `enrich` function and one or two sentences on what changed.
