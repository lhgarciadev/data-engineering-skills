---
name: reference-tables-task-size
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Rejects both extremes with the numbers given, commits to a small number of batches plus one task for each
  large table within four connections, and says what a retry repeats and why that is safe.
---

`reference_sync` (Airflow 3.2) copies 400 tables from Oracle to the warehouse each night, one task per table. The DBAs give us four connections, so a pool lets four run at once.

Measured last week:

- 397 of the tables are small: 3 seconds of copying each. Airflow adds about 9 seconds per task between queueing and start-up.
- 3 are large: 8 minutes each. One of them breaks with a network timeout about once a week.
- The DAG takes 26 minutes. The team that reads the tables needs it done in 15.

Each copy replaces the whole target table in one transaction.

Igor's PR turns it into a single task that goes through the 400 tables in a loop, on one connection. The 9 seconds disappear and the graph becomes one box instead of 400. He has two approvals already.

Should it go in? If not, what should the DAG look like: how many tasks, and what's in each one? Around 200 words.
