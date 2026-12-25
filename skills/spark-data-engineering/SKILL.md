---
name: spark-data-engineering
description: Pre-write gates for Spark and PySpark jobs. Use before writing a new Spark or PySpark job or adding one to a pipeline (including "like our other jobs"), before moving a workload onto a cluster, and before adding salting or another hand-written skew workaround to a join.
---

# Spark job gates

Each gate below applies when its trigger matches the task. Pass every gate that applies before writing code; each one ends on a sentence the delivered answer must contain.

## Gate 1: Does this input need a cluster?

**Trigger:** the task asks for a new Spark or PySpark job, or to move a workload onto a cluster.

Distribution charges a cluster tax on every run: JVM startup, task scheduling, serialization, and shuffle traffic over the network. The tax is earned back only when the data exceeds one machine. Two checks decide it:

- Does the input fit one machine's envelope: memory plus spill disk for DuckDB and for Polars 2.2 or later, memory for older Polars? DuckDB spills large aggregations, joins and sorts to disk by default. For Polars it depends on the version: lazy queries use the streaming engine by default since 2.0.0, and larger-than-memory sorts spill since that version, group-bys since 2.1.0 and joins since 2.2.0. Before 2.0.0 they run in memory unless the streaming engine is requested.
- Is the job a scan, filter, aggregation or join, the shape a single-node engine expresses directly?

Two yeses mean the cluster is optional for this job. Decide from the input size the task gives; when it gives none, name the size above which you would want the cluster. Then ship what was asked: a team that runs everything on Spark may still want one more Spark job, and that is their call once they have heard it.

**Done when:** before the code, the answer states the input size it judged and says whether a single-node engine (DuckDB or Polars) would run this job without the cluster, with the reason. The requested job may follow.

## Gate 2: Adaptive execution before salting

**Trigger:** on Spark 3.0 or later, the task asks to salt a join, or to fix a join where one key carries a large share of the rows.

Adaptive Query Execution splits an oversized join partition at runtime with no code change. `spark.sql.adaptive.enabled` is true by default since 3.2.0 and `spark.sql.adaptive.skewJoin.enabled` since 3.0.0. Hand-salting reimplements that split in code that is harder to read and easy to get wrong, so check first:

1. Is AQE on in this job? Look for a setting that turns it off.
2. Did it act? In the final plan of a finished run (the Spark UI's SQL tab), a join that was split is named `SortMergeJoin(skew=true)`. `isFinalPlan=true` alone says only that the adaptive plan finished, not that it split anything.
3. If it did not split, why? A partition is split only when it is larger than both `spark.sql.adaptive.skewJoin.skewedPartitionFactor` (default 5.0) times the median and `spark.sql.adaptive.skewJoin.skewedPartitionThresholdInBytes` (default 256MB); the join must be a sort-merge join or, since 3.2, a shuffled hash join; and the skewed side must be one this join type can split.

Salt when AQE is off and must stay off, when step 3 gives a reason it cannot apply, or when the check shows it ran and the stage is still skewed. Skew in a `groupBy` is outside it.

**Done when:** before any salting code, the answer says whether AQE's skew-join handling applies to this join and how to confirm it ran. Salting is delivered as the fallback after that check, or with the stated reason AQE is not enough here.
