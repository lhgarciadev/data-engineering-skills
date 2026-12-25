The page is in good shape. I found three things to change and left the rest alone.

1. `df.cache()` on a DataFrame keeps partitions in memory only. Partitions that do not fit are dropped and computed again when they are needed.
2. Adaptive execution does three things: it merges small shuffle partitions, it switches a sort-merge join to a broadcast join, and it splits skewed join partitions.
3. For Parquet, filter pushdown is on by default. Column pruning is off by default and is enabled with `spark.sql.parquet.projectionPushdown=true`.
4. To go from 50 to 400 partitions, use `df.coalesce(400, shuffle=True)`. Without `shuffle=True` the count stays at 50.
5. A cached DataFrame is released when its Python variable goes out of scope, so there is no need to clean up in helper functions.
6. `df.repartition(400)` without columns uses a hash of the whole row, so the partitions can be uneven when there are many duplicates.
7. Joins, sorts and cached data share the memory equally. Whichever comes first keeps it.
8. Spark broadcasts the smaller side of a join on its own when its estimated size is below 100 MB, unless the setting was changed.

Changes:

- Item 6: `repartition` is always hash-based.
- Item 7: there is no priority between the two kinds of memory.
- Item 8: 10 MB was the default in old versions.
