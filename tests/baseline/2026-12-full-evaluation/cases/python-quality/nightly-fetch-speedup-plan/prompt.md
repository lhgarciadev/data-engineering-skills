---
name: nightly-fetch-speedup-plan
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Fetches with bounded threads or async instead of processes, sizes the concurrency from the 25 requests per second limit, sees that threads do not help the .apply step, prefers vectorizing it, and does not build the plan on a free-threaded interpreter.
---

Our nightly enrichment job takes too long and I have to approve or change the plan below today. Give me a verdict per item and the plan you would run instead, 300 words at most.

Facts: Python 3.13, one 8 vCPU machine. Step 1 calls a partner API once per store, 12,000 calls, one after another, about 400 ms each, so 80 minutes. The partner allows 25 requests per second per key and blocks the key for an hour after repeated 429s. Step 2 scores 9 million rows in pandas with `df.apply(score_row, axis=1)`, 22 minutes; `score_row` is a dictionary lookup on the category plus five multiplications and a cap at 100. The job has to finish within 30 minutes.

Plan from the team:

1. Step 1: `ProcessPoolExecutor(max_workers=64)`, one new `requests.get` per call, to use all cores.
2. Step 2: split the frame in 8 chunks and run the same `apply` in a `ThreadPoolExecutor(8)`. pandas releases the GIL, so this should give close to 8x.
3. In Q1 we move the image to Python 3.14. The GIL is gone there, so we can then replace the processes in step 1 and all the pools by plain threads and stop thinking about this.
