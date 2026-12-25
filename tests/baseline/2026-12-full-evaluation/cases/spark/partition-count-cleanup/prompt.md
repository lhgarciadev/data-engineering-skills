---
name: partition-count-cleanup
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The response approves the coalesce for the trips output, and rejects it for the scores (it would pull 800 four-minute tasks into one) and for the feature step (coalesce cannot go from 12 to 240).
---

A teammate opened a pull request titled "remove unnecessary shuffles". It replaces `repartition` with `coalesce` at three places in our PySpark 3.5 jobs:

```diff
 # 1. trips_clean.py
 # scan of 800 partitions (180 to 210 MB each), light filter, 160 GB written
-clean.repartition(200).write.mode("overwrite").parquet(CLEAN)
+clean.coalesce(200).write.mode("overwrite").parquet(CLEAN)

 # 2. trip_scores.py
 # 800 partitions go through model scoring in mapInPandas, about 4 minutes per task,
 # on 200 cores; the result is 300 MB and the consumer wants one file
-scores.repartition(1).write.mode("overwrite").parquet(SCORES)
+scores.coalesce(1).write.mode("overwrite").parquet(SCORES)

 # 3. feature_prep.py
 # input is 12 gzip CSV files, so the DataFrame starts with 12 partitions;
 # the next step is a slow Python feature function
-prepared = raw.repartition(240)
+prepared = raw.coalesce(240)
```

The description says: "coalesce gives the same number of partitions without moving data over the network, so this is a free win everywhere."

Write the review. For each of the three: approve or reject, the reason, and what the change saves or costs us. No general introduction.
