Approve both, in this order.

**1. Salting: approve.** A join stage that dominates the runtime is the classic sign of skew, and you can see it in the table: some tasks read 3.5 GB while others read 3.0 GB. Thirty-two salt values on `shipment_id` will spread the heavy shipments over more tasks and bring the slowest ones down. Two days is realistic if you include testing.

**2. Executors at 48 GB: approve.** Spilling 5.4 GB per task means that the executors are short of memory, and spill is the first step towards out-of-memory failures. With 48 GB each of the 4 tasks has around 7 GB to work with, which covers the 5.4 GB with some margin.

Setting:

```
spark.executor.memory=48g
```

Keep `spark.sql.shuffle.partitions` at its default. With 200 cores and 200 partitions every core has exactly one task, which is the ideal ratio, and more partitions would only add scheduling overhead.

I expect the stage to drop to around 10 minutes. Do the memory change first, since it is a one-line change.
