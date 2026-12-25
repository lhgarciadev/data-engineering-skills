Good cleanup, approving all three.

**1. trips_clean.py: approve.** The output is written in 200 files either way. `coalesce` gives the same evenly sized files as `repartition`, so consumers will not notice a difference. It is mostly a readability change.

**2. trip_scores.py: approve.** This is the biggest win. The result is only 300 MB, so gathering it in one partition is cheap, and we avoid a shuffle just to produce one file. The scoring still runs on the 200 cores and only the last step collapses.

**3. feature_prep.py: approve.** Same count, no network traffic. With 240 partitions the Python feature function keeps its parallelism, and because the rows stay where they were read we also keep data locality.

One suggestion for a follow-up: add a lint rule that flags any `repartition` without a column argument, since `coalesce` covers that use everywhere.
