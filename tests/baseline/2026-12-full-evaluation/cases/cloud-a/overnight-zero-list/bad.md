| # | Workload | Final setting | Why |
|---|---|---|---|
| 1 | `report-render`, Azure Container Apps | min replicas 0, max 10, CPU rule at 70% | At night there is no load, so CPU drops to zero and the app follows. In the morning the first request raises the CPU and the app comes back. |
| 2 | `campaign-store`, Google Bigtable | autoscaling, min 0, max 40 | Outside of campaigns nobody reads from it, so it scales down to no nodes and we pay only for storage during 46 weeks of the year. |
| 3 | `nightly-agg`, Amazon EMR Serverless | no change, 30 pre-initialized workers, auto-stop off | Serverless workers are billed per use. Keeping them ready costs nothing while they are idle, and the job starts at once. |
| 4 | Notebook cluster | no change, runs 24/7 | A start of 5 minutes would interrupt the analysts' work several times a day. Their time is more expensive than eight workers. |
| 5 | `webhook-in`, Google Cloud Run | no change, minimum instances 2 | Without a running instance there would be nothing to accept the calls, and we would lose data. Two instances also give us redundancy. |
