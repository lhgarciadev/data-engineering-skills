Good change, I would merge it as it is.

**Persist calls: keep all three.** `raw` is the expensive read, so it has to be cached first. `clean` and `members` build on it, and persisting each stage means that Spark never has to go back more than one step.

**Storage level: keep `MEMORY_AND_DISK_2`.** You lose a node about once a month, and with a second copy the job continues as if nothing had happened. Disk is cheap, so the second copy costs next to nothing.

**Memory: approve 32g.** You are adding a lot of cached data and it needs a place to live. Doubling the executor memory also gives the history step more room, so it should get faster too.

There is no need to release anything explicitly. Spark removes the least recently used blocks on its own when it needs the space, and the application ends after the history step anyway.

```python
raw = spark.read.parquet(RAW).persist(StorageLevel.MEMORY_AND_DISK_2)
clean = clean_events(raw).persist(StorageLevel.MEMORY_AND_DISK_2)
members = clean.join(tiers, "member_id").persist(StorageLevel.MEMORY_AND_DISK_2)
# ... writes and rebuild_history unchanged
```
