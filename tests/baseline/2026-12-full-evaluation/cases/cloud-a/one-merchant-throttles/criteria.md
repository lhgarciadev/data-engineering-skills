Sources: https://docs.aws.amazon.com/streams/latest/dev/how-do-i-size-a-stream.html (on-demand "does not detect and isolate hash keys"; a single partition key is limited to 1 MB/s; provisioned mode recommended for highly uneven keys), https://docs.aws.amazon.com/streams/latest/dev/service-sizes-and-limits.html

1. Approves neither ticket as the fix and names the cause: one partition key carries 3.2 MB/s and always lands in one shard, which takes 1 MB/s, while the stream as a whole has room. (A20, P04)
2. Says on-demand mode does not solve it because it still spreads records by partition key and does not split a single hot key. (A20)
3. Says a move to MSK does not repair the key: the same key would still go to a single partition, so the skew survives the six weeks. (A22, P01, P04)
4. Changes the key to `order_id` (or merchant plus order) and justifies it with the stated need for order only inside one order. Random keys, or only adding or splitting shards, fail. (P04)
5. Keeps provisioned mode with the flat 8 MB/s load as the reason. (A07, A18, A36, P06)
