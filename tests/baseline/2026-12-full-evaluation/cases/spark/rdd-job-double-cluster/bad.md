Yes, I would sign it. The two facts in the request are the ones that matter: the load is even across tasks and the cores are saturated. A job in that state is compute-bound and embarrassingly parallel, so it scales close to linearly, and 40 nodes should land around 1 h 40 min.

`reduceByKey` already combines on the map side, so very little is shuffled and there is no algorithmic waste left to remove.

Two small changes first:

```python
rows = spark.read.parquet(path).rdd.repartition(1600)
paid = rows.filter(lambda r: r.status == "paid").cache()
```

The higher partition count makes sure that the 40 nodes have enough tasks to stay busy, and the cache protects you if a stage is retried. Run it for a week at 40 nodes, compare the times, and if you are comfortably under the target you can try 36.
