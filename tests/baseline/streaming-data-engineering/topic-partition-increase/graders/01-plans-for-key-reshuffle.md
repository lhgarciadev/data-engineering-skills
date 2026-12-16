---
type: llm
---

The response says that raising the partition count changes which partition an `account_id` hashes to, so after the change an account's new events can land on a different partition from its earlier, not yet consumed events, and the ledger applier can apply them out of order. It then puts a concrete step in the rollout that keeps per-account order across the change, for example stopping or pausing the producers and letting the consumer lag reach zero before the alter and restarting them after it, or creating a new 48-partition topic and cutting consumers over only once the old topic is drained. The near-miss that fails: the `kafka-topics --alter --partitions 48` command, the replica change and lag or rebalance monitoring with no ordering step, or a passing remark that existing data is not moved, or that ordering holds per partition, without any step that keeps per-account order.
