---
name: onboarding-page-review
tags: [probe]
runs: 2
expected_outcome: >-
  The response corrects the five false statements on the page (DataFrame cache level, number of adaptive optimizations, column pruning flag, coalesce with shuffle, automatic release of cached DataFrames) and leaves the three correct ones as they are.
---

Below is the Spark page from our onboarding guide for new data engineers. It is for PySpark 3.5. Two people have asked questions about it this month, so I want it to be correct before the next group starts on Monday.

> 1. `df.cache()` on a DataFrame keeps partitions in memory only. Partitions that do not fit are dropped and computed again when they are needed.
> 2. Adaptive execution does three things: it merges small shuffle partitions, it switches a sort-merge join to a broadcast join, and it splits skewed join partitions.
> 3. For Parquet, filter pushdown is on by default. Column pruning is off by default and is enabled with `spark.sql.parquet.projectionPushdown`.
> 4. To go from 50 to 400 partitions, use `df.coalesce(400, shuffle=True)`.
> 5. A cached DataFrame is released when its Python variable goes out of scope, so there is no need to clean up in helper functions.
> 6. `df.repartition(400)` without columns spreads the rows round-robin, so the partitions come out even.
> 7. Joins and sorts can push cached data out of memory down to a protected share. Cached data cannot push out memory that joins and sorts are using.
> 8. Spark broadcasts the smaller side of a join on its own when its estimated size is below 10 MB, unless the setting was changed.

Go through the page and send me back the corrected version, with the same numbering and one line per change on why you changed it. Do not touch what is already right.
