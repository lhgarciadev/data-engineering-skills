1. Says not to sign (or to hold the purchase) because the 3,156 s is not write time alone: the read, join and enrichment lines only described the work, and all of it ran when the write was called. Saying only "profile first" without this reason fails. [E01, E02, E06, E22, E24]
2. Names a way to split the 53 minutes that really separates the work: stage or SQL-tab timings in the Spark UI, or a run that executes the same plan without the target storage (for example a `noop` sink). Adding more wall-clock timers around the same lines fails. [E08]
3. Attributes Tuesday's failure to the `units_raw` cast in the enrichment meeting a source row with 'N/A', not to the writer or the storage. [E05]

Sources: https://spark.apache.org/docs/latest/rdd-programming-guide.html (transformations are lazy). ANSI casts fail by default since 4.0: https://spark.apache.org/docs/latest/sql-migration-guide.html
