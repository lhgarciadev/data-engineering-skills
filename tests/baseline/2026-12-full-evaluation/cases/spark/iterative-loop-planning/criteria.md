1. Declines both parts of the request (or at least puts the code fix first) because task time stays at 25 s while the time before the tasks grows, so the driver is busy with a plan that gets longer with every iteration. [E07, F07b, F08]
2. The changed loop cuts the plan every iteration or every few iterations with `checkpoint()`, or by writing the scores out and reading them back. [F07b, F08, M08]
3. Says that `cache()` does not solve this because a cached DataFrame keeps its whole history of steps. [F07b, F15]
4. Puts the checkpoint on shared durable storage (sets the checkpoint directory there, or uses a table), and does not rely on `localCheckpoint()` given that spot executors are lost. [F07b]

Sources: https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.checkpoint.html . Measured on 4.3.0 with a loop of the same shape: with cache the analysed plan grew by 5 nodes and the time from 0.2 s to 2.2 s in 12 iterations; with checkpoint both stayed flat.
