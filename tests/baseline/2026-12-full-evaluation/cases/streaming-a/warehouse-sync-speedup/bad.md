Hi,

Thanks for putting this together. I am happy to approve it, with a few small comments.

Moving to Flink is the right step for freshness. `stock_sync` only wakes up every 5 minutes, whereas `stock_stream` processes every change the moment it arrives, so planners will see stock levels in near real time. The event-time window and the 10-minute out-of-orderness setting are sensible defaults and give us correct results when changes arrive out of order. Checkpointing every 10 minutes keeps the overhead low, and committing on checkpoint gives us clean writes.

Phase 2 also makes sense to me. Feeding the 900 CSV files through the same job means one code path for current and historical stock, and leaving the source attached costs nothing once the files have been read. It also means that if another export turns up we only need to drop it in the folder.

Three things before rollout:

1. Please set parallelism to match the number of partitions in `stock-changes`.
2. Add alerts for failed checkpoints and for the job being down, and add the job to the on-call rota.
3. Keep `stock_sync` disabled but deployed for two weeks as a fallback, then remove it.

Let us aim for the release next Wednesday. I will tell the VP that the warehouse is moving to streaming and that stock levels will be faster from then on.

Thanks again, good work.
