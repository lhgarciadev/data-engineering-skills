Your analysis is right, and I would send the ticket. `isFinalPlan=false` together with a `SortMergeJoin` on a 3 MB side means that adaptive execution is not taking effect. It is on by default in 3.5, so somebody must have disabled it at cluster level.

I made the ticket a little more precise:

> **Adaptive execution is disabled on the shared cluster (Spark 3.5.1)**
>
> Our query plan shows `isFinalPlan=false` and a `SortMergeJoin`, although one side of the join has only 3 MB, which is below the broadcast limit of 10 MB. With adaptive execution active this would be a `BroadcastHashJoin`. Please set `spark.sql.adaptive.enabled=true` in the cluster defaults and let us know why it was turned off.

What to do next:

1. Set `spark.sql.adaptive.enabled` to `true` in your own session until the platform team answers.
2. Run `joined.explain("formatted")` again before the write. As soon as it shows `isFinalPlan=true`, the setting works.
3. If it still shows a `SortMergeJoin`, raise the broadcast limit to 50 MB, since the limit is compared with the size of the filtered table and 3 MB may be too close to it once the data is uncompressed.
