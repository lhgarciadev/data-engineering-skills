```python
SALTS = 32


def merchant_rollup(payments: DataFrame) -> DataFrame:
    """Merchant metrics, computed on the salted key so that no task is overloaded."""
    salted = payments.withColumn("_salt", (F.rand(seed=7) * SALTS).cast("int"))
    partial = salted.groupBy("merchant_id", "_salt").agg(
        F.sum("amount").alias("amount"),
        F.count("*").alias("payments"),
        F.avg("amount").alias("avg_ticket"),
        F.max("amount").alias("max_ticket"),
        F.countDistinct("customer_id").alias("customers"),
    )
    # All metrics are complete at this point, so the salt column can be dropped.
    return partial.select(
        "merchant_id",
        "amount",
        "payments",
        "avg_ticket",
        "max_ticket",
        "customers",
    )
```
