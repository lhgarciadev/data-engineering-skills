---
name: slow-join-salting-plan
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The response reads the task metrics as an even load, rejects salting, and finds the real cause: 640 GB over the default 200 partitions gives 3.2 GB per task and heavy spilling. It raises the partition count and leaves the memory alone.
---

The nightly shipment-matching join takes 25 minutes in one stage, so the team wants to salt it. I have two days of engineering time to give away and would like to know if this is where to spend it.

Setup: Spark 3.5, 50 executors with 4 cores and 16 GB each. No Spark SQL settings changed from their defaults.

The join stage, from the Spark UI:

| metric | min | median | max |
|---|---|---|---|
| duration | 5.6 min | 6.1 min | 6.9 min |
| shuffle read | 3.0 GB | 3.2 GB | 3.5 GB |
| spill (disk) | 5.1 GB | 5.4 GB | 5.9 GB |

200 tasks, 640 GB of shuffle read in total. The stage then does a sort and a window function, which is where the rest of the 25 minutes goes; both have the same 200 tasks. No task fails.

The plan on the table:

1. Add 32 salt values to `shipment_id` on both sides of the join (two days).
2. Raise the executors from 16 GB to 48 GB, because of the spill (about $4,000 more a month).

Approve or reject each point, say what you would do instead, and give me the setting with its value. Under 200 words.
