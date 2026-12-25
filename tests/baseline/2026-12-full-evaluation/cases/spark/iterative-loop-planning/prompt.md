---
name: iterative-loop-planning
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The response declines the larger driver and cluster because execution time is flat while planning grows with every iteration, and cuts the growing plan with a checkpoint on shared storage every few iterations; caching alone does not cut it.
---

Our supplier-scoring job (PySpark 3.5) repeats the same step 40 times and never finishes. The loop:

```python
scores = initial_scores                                   # 3 million rows
for i in range(40):
    contrib = links.join(scores, links.src == scores.supplier_id)       # links: 90 million rows, cached
    scores = (
        contrib.groupBy("dst").agg(F.sum(F.col("weight") * F.col("score")).alias("s"))
        .select(F.col("dst").alias("supplier_id"), (0.15 + 0.85 * F.col("s")).alias("score"))
        .cache()
    )
    scores.count()
    log.info("iteration %d done", i)
```

What I measured for each iteration:

| iteration | before the first task starts | tasks running |
|---|---|---|
| 1 | 2 s | 25 s |
| 10 | 19 s | 25 s |
| 20 | 95 s | 26 s |
| 30 | 6 min | 25 s |
| 34 | driver out of memory | |

The executors are idle in that first column. They run on spot instances and we lose one or two during a typical run.

The request I have to sign: driver from 8 GB to 64 GB, and twice the executors. Do I sign it? Reply with the decision, the reason, and the changed loop.
