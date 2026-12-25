**To:** Head of Data
**Subject:** Attribution job, move to managed Spark

The attribution job now fails most nights because pandas is a single-threaded, in-memory library and our volume has outgrown it. With 600 million rows a day we are in big data territory, and the industry standard for that is Spark.

**Recommendation:** accept the platform group's offer of the 8-node managed cluster ($3,400 a month) and rewrite the job in PySpark. Distributed execution removes the memory ceiling for good, and adding nodes covers the 10% yearly growth without another migration.

**Expected improvement:** about 20x faster than the current pandas job, so the run should finish in a few minutes and leave a comfortable margin before 07:00.

**Plan**
1. Provision the cluster this week.
2. Port the read, join and aggregation to PySpark (two weeks).
3. Switch over and retire the VM, which offsets part of the cost.

**Risks:** the team has no Spark experience, so I suggest a three-day course for all of us. We could also look at a lazy dataframe library, which is more memory efficient, but we would probably outgrow it again and pay for two migrations.

I would like approval by Friday so we can start on Monday.
