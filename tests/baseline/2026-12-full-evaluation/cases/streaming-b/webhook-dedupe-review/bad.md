Merge PR 2.

- PR 1: a valid alternative. Adding `delivered_at` to the keys lets Spark clean old state, so it would also fix the slowdown. I would keep it as plan B because it changes the key of the state and so needs a new checkpoint.
- PR 2: the best option. The provider retries for 72 hours, so a 72-hour watermark covers every possible repeat, and Spark will remove the ids older than that. The state will come down by itself after three days.
- PR 3: also reasonable. 0.3% is really low, and nearly all repeats come within an hour, so if the slowdown becomes urgent you can remove the step today and clean the table once a month.

The lines to merge:

```python
.withWatermark("delivered_at", "72 hours")
.dropDuplicates(["event_id"])
```

Cost: nothing extra. The watermark is only a parameter, and the state will be smaller than it is now. If the batches are still slow next week, increase `spark.sql.shuffle.partitions` and give the executors more memory.
