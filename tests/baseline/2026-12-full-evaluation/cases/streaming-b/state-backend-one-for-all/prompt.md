---
name: state-backend-one-for-all
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Two jobs, two answers: RocksDB plus a 30-day expiry for the visitor job, whose state outgrows the heap in about two weeks; heap for the tiny, CPU-bound price job. Not ForSt, still experimental.
---

We need to pick the state backend for two new Flink 2.2 jobs and I would like one answer for both, so the ops runbook stays short.

**visitor-cap**: limits how often a visitor sees the same ad. Keyed by `visitor_id`, it keeps a small object per visitor (about 1.2 KB on the heap, 700 bytes serialized). About 8 million visitor ids we have never seen before show up every day. The rule only looks at the last 30 days. State today is a plain `ValueState<VisitorAds>` that is updated on every impression. 9,000 events/s, CPU at 20%.

**quote-spread**: keeps the last bid and ask for 3,000 instruments, 200 bytes each. 400,000 events/s, CPU at 75%, and the desk complains about every extra millisecond.

Cluster for each job: 10 TaskManagers, 16 GB of heap each, plus a 200 GB local NVMe disk each.

The options on the table:
1. Leave what our project template has, which is no setting at all. Both jobs passed a two-day load test like that with no problem.
2. RocksDB for both, "to be safe".
3. ForSt for both. It is the newest one, it writes to object storage and so we would never have to think about size again.

Which do we go with, and is there anything to change in the jobs themselves? Send me the decision with the arithmetic behind it, in 250 words or less.
