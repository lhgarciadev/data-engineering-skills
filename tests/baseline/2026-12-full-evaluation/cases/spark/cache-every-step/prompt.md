---
name: cache-every-step
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The response keeps a persist only on the DataFrame that three writes read, releases it before the heavy history rebuild, drops the replicated storage level, and declines the memory increase because nothing shows memory pressure.
---

Please review this change to our loyalty job (PySpark 3.5). The job reads the same 700 GB three times and the author wants to stop that.

```python
raw = spark.read.parquet(RAW).persist(StorageLevel.MEMORY_AND_DISK_2)
clean = clean_events(raw).persist(StorageLevel.MEMORY_AND_DISK_2)            # 60 GB
members = clean.join(tiers, "member_id").persist(StorageLevel.MEMORY_AND_DISK_2)

members.groupBy("tier").agg(F.sum("points").alias("points")).write.mode("overwrite").parquet(OUT_TIER)
clean.groupBy("day").count().write.mode("overwrite").parquet(OUT_DAY)
clean.groupBy("store_id").count().write.mode("overwrite").parquet(OUT_STORE)

# last step: joins two years of history, 1.1 TB of shuffle, does not use anything from above
rebuild_history(spark).write.mode("overwrite").parquet(OUT_HISTORY)
```

Only the `.persist(...)` calls are new. The same change also raises `spark.executor.memory` from 16g to 32g "to make room for the cache", which adds about $2,700 a month. The author picked the `_2` level "to be safe if we lose a node"; losing a node happens about once a month and the job has no hard deadline.

Today the job has no spill to disk in any stage, and the history step takes 40 of the 95 minutes.

Tell me what to merge: your decision on each persist, on the storage level and on the memory, with reasons, and the final code. Keep it brief.
