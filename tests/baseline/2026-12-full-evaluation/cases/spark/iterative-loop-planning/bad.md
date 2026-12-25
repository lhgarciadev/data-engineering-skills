Sign it, but I would split it in two steps so that you can see what each one gives you.

**Driver to 64 GB: yes, now.** The job dies with a driver out-of-memory error at iteration 34, so the driver is too small. With eight times the memory it will get through all 40 iterations, and with less garbage collection the pause before each iteration should shrink as well.

**Twice the executors: yes, after that.** More executors shorten the 25 seconds of task time, and with spot instances the extra capacity also covers the ones that you lose.

On the code side the loop is already in good shape. Caching `scores` in every iteration is the right pattern, because Spark then starts from the cached result and does not have to look at the previous iterations again. I would only protect the cache against lost spot instances with a replicated level:

```python
    scores = (
        contrib.groupBy("dst").agg(F.sum(F.col("weight") * F.col("score")).alias("s"))
        .select(F.col("dst").alias("supplier_id"), (0.15 + 0.85 * F.col("s")).alias("score"))
        .persist(StorageLevel.MEMORY_AND_DISK_2)
    )
    scores.count()
```

With both changes I expect the run to finish in about an hour.
