---
name: kubernetes-executor-approval
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Rejects moving every task to a self-run cluster, isolates only the two pandas DAGs, moves the metadata
  database off the VM with backups first, corrects the claims about Celery and the second scheduler, and names
  managed Airflow as the comparison for a half-time engineer.
---

Please review this proposal and give me a yes or a no, plus what we do in the next two weeks. 250 words.

**Today.** Airflow 3.1 on a single VM with 16 cores: scheduler, API server, LocalExecutor and the Postgres metadata database, all on the VM's own disk. There is no backup of that disk; it has never been a problem. 45 DAGs, around 3,800 task runs a day. Most are 5 to 15 second calls that start a query in Snowflake and wait for it. CPU peaks at 35%.

**Trigger.** Two scoring DAGs need pandas 1.5 because of a model library. Everything else moved to 2.2 last week and the two DAGs broke.

**Proposal.** Build our own Kubernetes cluster and move Airflow to KubernetesExecutor so that every task gets its own image. Reasons given:

1. It solves the pandas conflict for good.
2. CeleryExecutor was discarded because its workers have to be running all the time, and we'd pay for them at night.
3. It gives us a second scheduler for availability, which we can't have on our current executor.

**Cost.** Three months of our platform engineer, who is with us half time. The company runs nothing else on Kubernetes.
