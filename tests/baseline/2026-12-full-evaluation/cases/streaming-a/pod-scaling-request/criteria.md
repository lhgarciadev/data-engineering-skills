Verified: https://kafka.apache.org/43/javadoc/org/apache/kafka/clients/consumer/KafkaConsumer.html (one consumer per partition in a group, reassignment, `max.poll.interval.ms`).

1. Does not approve 32 pods, because 12 partitions give work to at most 12 members and 4 pods are idle already. (L2, L9, L16, A15)
2. Connects the numbers: 500 records at 0.7 s is about 350 s, longer than the 300 s poll limit, so members are removed from the group and the partitions keep moving. The fix acts on that (fewer records per poll, a longer interval, batched or parallel pricing calls, or the slow API itself). (L16, L18, L37)
3. Explains the duplicates as batches inserted but not committed when the partition moved, then processed again by the next owner, and drops the ticket against the producer. (S4, L17, L29, L37)
4. Computes the time left: 14 h old, growing half an hour per hour, against 24 h retention, so data starts to expire unread in about 20 hours, around 14:00 tomorrow. Raises `retention.ms` as an early step. (L31, A14c, U13)
5. Replaces the alert with one on lag that keeps growing (or age of the oldest record against retention) and adds one on rebalance rate, so that a short spike during a deployment does not page anyone. (L18, L37, A14c, A14d)
