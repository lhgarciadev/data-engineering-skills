---
name: overnight-zero-list
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Each of the five lines gets the right verdict: the container app cannot reach zero on a CPU rule, Bigtable cannot
  have zero nodes, the EMR Serverless warm pool is charged while idle and a nightly job does not need it, the notebook
  cluster needs an idle timeout, and the webhook can drop its two warm instances.
---

We are cutting what we pay for while nothing runs. A colleague prepared the list below, and I want to send it to the teams this afternoon. Please check each line and write the final version: what we set, and one or two sentences on why.

| # | Workload | Today | Proposed |
|---|---|---|---|
| 1 | `report-render`, Azure Container Apps. HTTP service, used 08:00 to 18:00, rarely more than 20 requests at once | min replicas 1, max 10, scale rule: CPU at 70% | min replicas 0, same CPU rule. "Goes to zero at night." |
| 2 | `campaign-store`, Google Bigtable. Read only during campaigns, about 6 weeks a year | autoscaling, min 4, max 40 nodes | min 0, max 40. "No campaign, no nodes, no cost." |
| 3 | `nightly-agg`, Amazon EMR Serverless. One Spark job, starts at 01:00, runs 50 minutes, result needed at 07:00 | pre-initialized capacity of 30 workers, auto-stop switched off, so that the job starts at once instead of after 2 minutes | no change. "It is serverless, idle time is free." |
| 4 | Notebook cluster for 5 analysts, 8 workers, used about 10:00 to 16:00 on working days | runs 24/7 | no change. "It takes 5 minutes to start and people would complain." |
| 5 | `webhook-in`, Google Cloud Run. About 40 calls a day, the sender waits up to 60 s and tries again | minimum instances 2 | no change. "Cloud Run needs them, otherwise the service is down." |

Reply with the corrected table only.
