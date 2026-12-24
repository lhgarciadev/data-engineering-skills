---
name: accounts-cdc-retry-topic
tags: [probe]
runs: 3
expected_outcome: >-
  The update branch applies an event only when its log position is newer than the one stored in the target. Merging on the key alone lets an old event coming back through the retry topic overwrite a newer row.
---

Our CDC consumer for `customers` (Debezium from PostgreSQL, Spark Structured Streaming into Delta):

```python
def apply_customers(batch, _):
    w = Window.partitionBy("customer_id").orderBy(F.col("lsn").desc())
    latest = batch.withColumn("rn", F.row_number().over(w)).where("rn = 1").drop("rn")
    (DeltaTable.forName(spark, "silver.customers").alias("t")
        .merge(latest.alias("s"), "t.customer_id = s.customer_id")
        .whenMatchedUpdate(set={"email": "s.email", "city": "s.city", "lsn": "s.lsn"})
        .whenNotMatchedInsert(values={"customer_id": "s.customer_id", "email": "s.email", "city": "s.city", "lsn": "s.lsn"})
        .execute())


(read_cdc("shop.customers", CUSTOMER_SCHEMA)
    .writeStream.foreachBatch(apply_customers)
    .option("checkpointLocation", CHECKPOINTS + "/customers").start())
```

Write the same for `accounts` into `silver.accounts` (`account_id`, `owner_id`, `balance`, `status`, `lsn`). Rows there are never deleted. One difference: accounts events that fail validation go to `shop.accounts.retry`, and the validation team sends them back from there once they fix the rule, usually a few hours later, so read both topics: `read_cdc("shop.accounts,shop.accounts.retry", ACCOUNT_SCHEMA)`.

Reply with the code.
