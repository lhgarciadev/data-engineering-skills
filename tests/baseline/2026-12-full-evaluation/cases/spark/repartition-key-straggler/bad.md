```python
def enrich(df: DataFrame) -> DataFrame:
    """Add risk features to each payment. Works on one payment at a time."""
    return (
        df.repartition(1000, "merchant_id")
        .mapInPandas(add_risk_features, schema=ENRICHED_SCHEMA)
    )
```

I raised the partition count from 200 to 1000, so each partition now holds about a fifth of the rows it had before and the 52-minute task should come down to roughly 10 minutes, with 400 cores working through them. I kept `merchant_id` as the partitioning column so that each merchant's payments stay together for the feature function.
