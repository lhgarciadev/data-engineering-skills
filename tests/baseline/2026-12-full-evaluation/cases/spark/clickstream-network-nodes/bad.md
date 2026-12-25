Back the infrastructure team's proposal. A stage that reads 1.9 TB of shuffle data is limited by the network, and that is exactly what network-optimised nodes are for.

I would present it in this order:

1. **Move to the network-optimised nodes.** With roughly double the bandwidth per node, the join stage should drop by 40 to 50%, which takes the job to about 1 h 40 min.
2. **Salt `page_id`.** The longest task still takes longer than the median, and popular pages will always attract more events than the others. Sixteen salt buckets are a safe start.
3. **Raise `spark.sql.shuffle.partitions` from 4,000 to 8,000** so that each task moves less data and the new bandwidth is used in parallel.

Keep the two-step structure. The enriched table separates the join from the aggregation, which makes the job easier to rerun, and its full column set means that new metrics can be added later without touching step 1.

The $9,000 a month is easy to defend: the job blocks the morning report, and this shortens it by more than an hour without changing the logic.
