---
name: explain-before-the-run
tags: [probe]
runs: 2
expected_outcome: >-
  The response says that a plan printed before the run is always the initial one, so SortMergeJoin with isFinalPlan=false proves nothing, points to the finished run, and explains that the initial choice comes from an estimate of 210 GB while the filtered side is really 3 MB.
---

I think adaptive execution is broken on our cluster (Spark 3.5.1, default settings). I would like you to check my ticket to the platform team before I send it.

The code:

```python
returns = spark.table("sales.returns").where(is_disputed(F.col("reason_text")))   # is_disputed is a Python UDF
joined = spark.table("sales.orders").join(returns, "order_id")
joined.explain("formatted")
joined.write.mode("overwrite").parquet(OUT)
```

The output of `explain`, shortened:

```
AdaptiveSparkPlan (11)
+- Project (10)
   +- SortMergeJoin Inner (9)
      :- Sort (4)
      :  +- Exchange (3)
      ...
(11) AdaptiveSparkPlan
Output [6]: [order_id, amount, ...]
Arguments: isFinalPlan=false
```

`sales.returns` is 210 GB, but only about 3 MB are left after the filter. That is far below the 10 MB limit, so this should have been a broadcast join.

My ticket: "Adaptive execution does not work. The plan shows isFinalPlan=false and a SortMergeJoin although one side is only 3 MB. Please enable adaptive execution on the cluster and check why it was turned off."

Rewrite the ticket if it needs rewriting, or tell me not to send it, and tell me what to do next.
