**Approve ticket A now, and plan ticket B for next quarter.**

The stream is throttling because we have outgrown a fixed number of shards. On-demand mode is made for this: Kinesis watches the traffic and adds capacity wherever it is needed, so the big merchant gets as much throughput as it requires and the exceptions disappear. It is also a single setting that can be changed today without touching the producers, and we will not have to count shards again.

In the medium term I would still do ticket B. Kafka handles large customers better, because a partition does not have the 1 MB/s limit, and its ordering is stronger than what Kinesis offers. With the same `merchant_id` keys the migration is simple for the producers, and all events of a merchant stay in order, which is a nice property to have even if nobody needs it today. Six weeks is a fair price for removing the bottleneck for good.

What I would do this week:

1. Switch `order-events` to on-demand mode.
2. Raise the producers' retry count to 10 so that nothing is lost while Kinesis scales.
3. Add an alarm on `WriteProvisionedThroughputExceededException`.
4. Open the MSK project and assign two engineers.
