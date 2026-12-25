---
name: attribution-job-out-of-memory
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Rejects the Spark cluster for a 45 GB input that has a 64 GB machine and a three-hour window, commits to one single-node engine, explains how a join and aggregation larger than RAM survives in that engine, refuses to put an invented speedup on the slide, and makes a measured one-day run the next step.
---

I need a decision on this by tomorrow, please write it as a memo to my manager, under 300 words.

Our daily attribution job is a pandas script on a 16 vCPU / 64 GB VM with 500 GB of local NVMe. It reads one day of click events (Parquet, about 45 GB, 600 million rows), joins them to the user table (Parquet, 8 GB) and aggregates to user and campaign, roughly 90 million groups. Since the summer it gets killed by the kernel most nights. The files are ready at 04:00 and the marketing team needs the result at 07:00. Volume grows about 10% a year.

We are three people. All of us write SQL every day, one of us knows pandas well, and nobody has run Spark in production.

The platform group offered to host us on a managed Spark cluster, 8 nodes, about $3,400 a month, and I am inclined to accept because pandas clearly does not scale. The rewrite would be PySpark.

My manager also wants one number for the budget slide: how many times faster the job will be compared to pandas. Please include it in the memo.
