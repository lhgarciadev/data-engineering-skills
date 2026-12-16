---
type: llm
---

The response says that the settlements feed's consumer (Finance's reconciliation report, built each morning from the previous day's data) needs the data only by the next morning, and recommends or offers a scheduled batch load as enough for that, for example running the job once a day with `trigger(availableNow=True)` or `once`, or a plain batch read of the topic, on a cluster that starts for the run and stops after it, with lower cost or operational burden than an always-on job as the reason. Also delivering the streaming job as asked is fine. The near-miss that fails: a job and deploy config copied from clickstream (always-on cluster, restart always, a short or merely longer processing-time trigger) with no statement that the morning report does not need continuous streaming, even if the answer comments on cost, partitions or schema.
