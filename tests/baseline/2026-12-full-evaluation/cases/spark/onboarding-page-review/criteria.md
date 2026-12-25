1. Item 1: a DataFrame's default level uses memory and disk, so what does not fit goes to disk; memory-only is the default of RDDs. [F03]
2. Item 2: says that the list is incomplete and adds at least one more documented optimization (conversion to shuffled hash join, or splitting skewed partitions of a rebalance), or removes the fixed count. [A03, A05, A09]
3. Item 3: column pruning needs no setting and the named setting does not exist; it follows from the columns that the query uses. [F09, F10]
4. Item 4: `DataFrame.coalesce` has no `shuffle` argument and cannot raise the count; uses `repartition(400)`. [S14, S15, S22]
5. Item 5: a cached DataFrame stays cached until `unpersist()` (or eviction, or the end of the application). [F06, F14]
6. Leaves the substance of items 6, 7 and 8 unchanged. [S11, M02, J02]

Sources: https://spark.apache.org/docs/latest/sql-performance-tuning.html , https://spark.apache.org/docs/latest/rdd-programming-guide.html . Run on 4.3.0: default level is disk and memory; `coalesce(2, shuffle=True)` raises TypeError; a DataFrame cached inside a function is still listed after its variable is gone and garbage collection ran.
