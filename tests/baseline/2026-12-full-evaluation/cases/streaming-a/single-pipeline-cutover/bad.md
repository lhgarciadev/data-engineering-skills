Good plan overall. Moving to a single pipeline will cut cost and simplify operations.

**Step 1: approve.** Spark is slower and more expensive than Flink, and a nightly job no longer fits a modern stack. Removing it saves a cluster.

**Step 2: approve.** Once everything is streaming there is no batch layer left, so the lake and Trino have no purpose. Analysts can query `metrics_hourly` instead, and finance can be given a scheduled extract of the same table. This is where most of the savings are. Give users two weeks' notice.

**Step 3: approve.** This is the standard approach: replaying from Kafka replaces the recompute. Stop the job, truncate the table, reset offsets with `kafka-consumer-groups.sh --reset-offsets --to-earliest --execute` and start the new version. Do it in a quiet period, since dashboards will be empty until the job catches up, and put a banner on them.

**Step 4: approve.** Unlimited retention means we can always replay everything, which is what makes this architecture safe. Storage is cheap. Apply `retention.ms=-1` to all 46 topics in one go so there are no exceptions to remember.

**Order for Monday**

1. Step 1, delete the Spark job.
2. Step 2, delete the lake and the Trino cluster.
3. Step 3, publish the recompute runbook.
4. Step 4, change retention.

After that, point `metrics_hourly_v` directly at `metrics_hourly` and watch the figures for a week. I would also add an alert on Flink checkpoint failures, since it is now the only producer.
