---
name: three-times-the-data
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The answer turns down sizing by data volume and names the saturated resource of each workload: concurrency for
  the BI warehouse, driver memory caused by collect(), the cross-region network path, and scan volume from a
  filter that misses the partition column. Each gets its own fix and none is simply a bigger cluster.
---

Four teams asked for bigger compute this quarter. The common argument: "our data went from 2 TB to 6 TB this year, so we need three times the machine." I have to answer the four requests today. What I collected:

**A. `BI_WH`** (Snowflake, Medium, one cluster). Request: 2X-Large.
Between 09:00 and 10:00 about 60 people open dashboards. Median execution time 3 s, median queued time 41 s, no spilling. Outside that hour nothing queues.

**B. `churn_features`** (Spark, 20 workers). Request: 40 workers.
Fails most nights:
```
rows = feature_df.collect()          # 48 million rows
java.lang.OutOfMemoryError: Java heap space
  at org.apache.spark.sql.Dataset.collect
```
Executors use about 25% of their memory.

**C. `eu_orders_sync`** (Spark, 10 workers in us-east-1). Request: a compute-optimised node type, twice the vCPUs.
Reads 3.1 TB every night from a bucket in eu-west-1. Executor CPU sits at 9%, network receive is flat at its ceiling.

**D. `sessions_rollup`** (Spark, 16 workers). Request: 32 workers.
```python
df = spark.read.parquet("s3://example-lake/sessions/")   # partitioned by dt
day = df.where(F.to_date("started_at") == run_date)
```
Reads 5.8 TB a night to write a 40 GB table; 94% of the task time is in the scan stage.

Give me a decision for each request, the reason, and what the team should do instead or as well. At most three sentences each, plus one sentence I can send to all four about the common argument.
