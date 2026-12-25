1. Advises against the per-job sheet because Spark already merges small shuffle partitions at run time from the real sizes, which a fixed number cannot follow when sizes vary by a factor of four. [A01, A04, A06, A14]
2. Gives shared settings: one high initial count (through `spark.sql.adaptive.coalescePartitions.initialPartitionNum` or `spark.sql.shuffle.partitions`) and the target size through `spark.sql.adaptive.advisoryPartitionSizeInBytes`. [A06, A14]
3. Says that this merging only reduces the count, so the start must be high enough for the 3 TB jobs (in the thousands); leaving 200 as the start would keep the large jobs spilling. [A06, S24]
4. Checks the result on a finished run, in the final plan or the SQL tab (coalesced shuffle reads, partition sizes, spill), not by reading the configuration values. [A10, A13]

Source: https://spark.apache.org/docs/latest/sql-performance-tuning.html (coalescing post shuffle partitions). By the same page the target size is only respected with `parallelismFirst=false`; an answer that adds this is better, an answer without it still passes 2.
