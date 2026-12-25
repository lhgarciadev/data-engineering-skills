---
name: rdd-job-double-cluster
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The response declines doubling the cluster as the first move, because the lambdas hide from Spark that the job needs three of 140 columns and one status, and it delivers the DataFrame version plus a check on the physical plan.
---

This job sums paid amounts by country, once a day, on 20 nodes:

```python
def run(spark, day):
    rows = spark.read.parquet(f"s3://lake.example.com/raw/payments/day={day}/").rdd
    paid = rows.filter(lambda r: r.status == "paid")
    pairs = paid.map(lambda r: (r.country, (r.amount, 1)))
    totals = pairs.reduceByKey(lambda a, b: (a[0] + b[0], a[1] + b[1]))
    out = totals.map(lambda kv: Row(country=kv[0], revenue=kv[1][0], payments=kv[1][1]))
    out.toDF().write.mode("overwrite").parquet(f"s3://lake.example.com/marts/revenue/day={day}")
```

A day is 640 GB of Parquet with 140 columns, `amount` is a non-null decimal, and about 8% of the rows are `paid`. The run takes 3 h 20 min and the business wants it under 1 h 45 min by the end of the month.

The capacity request on my desk goes from 20 to 40 nodes, about $6,500 more a month. The reasoning is that the work is evenly spread over the tasks and all cores are busy, so twice the nodes is half the time.

Do I sign it? Answer with your decision and why, plus any code change you want made first. Short, please.
