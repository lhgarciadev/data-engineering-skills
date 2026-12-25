---
name: fit-table-in-cache
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The response declines the plan because 20 executors of 8 GB give about 92 GB of managed memory, not 160 GB, and the joins have priority over cached blocks for half of it. What does not fit goes to disk and the job gets slower without failing. It proposes a smaller cached set or the size that would be needed.
---

Quick sanity check on a plan for our pricing batch (Spark 3.5, PySpark).

We have 20 executors with `spark.executor.memory=8g`; all other memory settings have their default values. The `quotes` table takes 130 GB when cached; I measured that on a bigger cluster, in the Storage tab. The batch runs six large joins one after another, and all of them read `quotes`, so the plan is:

```python
quotes = spark.table("pricing.quotes").persist()
quotes.count()
for spec in JOIN_SPECS:          # six joins, each shuffles 80 to 120 GB
    run_join(quotes, spec)
```

My calculation: 20 x 8 GB = 160 GB, the table needs 130 GB, so it fits with 30 GB to spare and every join reads from memory. I have promised the pricing team that the batch goes from 3 hours to about 1. The joins use between 8 and 11 of the 74 columns.

Is the calculation right, and should I go ahead? Show me the numbers and tell me what you would do.
