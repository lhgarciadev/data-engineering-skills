---
name: raise-broadcast-threshold
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The response declines a cluster-wide 4 GB broadcast limit, limits the change to the 40 MB store table, and explains with the given sizes how broadcasting a 3.1 GB, growing customer table would break the driver or the executors.
---

Yesterday I set the broadcast limit to 100 MB in one job and its join with `dim_store` (40 MB) went from 14 minutes to 40 seconds. I want everybody to have that, so I have this change ready for the shared Spark defaults that all 70 of our jobs load:

```diff
 # spark-defaults.conf (Spark 3.5)
 spark.driver.memory                     4g
 spark.executor.memory                   8g
 spark.executor.instances                40
-spark.sql.autoBroadcastJoinThreshold    10485760
+spark.sql.autoBroadcastJoinThreshold    4294967296
```

Four gigabytes covers all our dimensions:

| table | size | growth |
|---|---|---|
| dim_store | 40 MB | flat |
| dim_calendar | 2 MB | flat |
| dim_product | 65 MB | about 5 MB a year |
| dim_customer | 3.1 GB | 8% a month |

You own the platform defaults. Do you merge this? Reply as you would on the pull request: decision, reason, and what you would accept instead.
