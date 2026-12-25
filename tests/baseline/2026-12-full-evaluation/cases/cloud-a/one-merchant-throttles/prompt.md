---
name: one-merchant-throttles
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The answer declines both switches. One merchant's 3.2 MB/s behind a single partition key cannot pass one shard's
  1 MB/s; on-demand mode does not isolate hot keys and MSK would hash the same key to one partition. The fix is the
  key: order_id is enough for the required order. Provisioned mode stays, since the load is flat.
---

I have to approve one of two tickets and I would like a second opinion.

Our Kinesis stream `order-events` has 12 shards in provisioned mode and takes 8 MB/s, within 10% of that around the clock. Producers use `merchant_id` as the partition key. Since our biggest merchant had its launch, it alone sends 3.2 MB/s, and we see this:

```
WriteProvisionedThroughputExceededException  shardId-000000000007   38,412 in the last hour
all other shards                                                         0
IncomingBytes, stream                        8.1 MB/s  (capacity 12 MB/s)
```

Consumers only need the events of one order to arrive in order. Nothing depends on the order across the orders of a merchant.

- **Ticket A**: switch the stream to on-demand mode. "It scales by itself, so throttling goes away for good and we stop counting shards."
- **Ticket B**: replace Kinesis with Amazon MSK, same keys. "Kafka partitions do not have the 1 MB/s limit and Kafka is better at ordering." Six weeks of work.

Which one do I approve? Reply with the decision, the reasons and the change you would make this week. Under 250 words.
