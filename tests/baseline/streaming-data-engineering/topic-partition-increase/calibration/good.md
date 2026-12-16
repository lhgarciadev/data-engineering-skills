**Ordering across the change, read this first.** The producers send each record to hash(`account_id`) mod partition count. Going from 12 to 48 moves about three in four accounts to a different partition, while their earlier events are still queued in the old partition behind 300k of lag. The applier would then process an account's new events (new partition, no lag) before its older ones, and apply withdrawals ahead of the deposits that fund them. So the alter must happen with the topic drained: stop producing, let lag reach zero, add partitions, then resume.

**1. Add the partitions** (online, no broker restart; partitions can only be increased, never reduced):

```bash
kafka-topics.sh --bootstrap-server kafka-1.example.com:9092 \
  --alter --topic account-events --partitions 48

kafka-topics.sh --bootstrap-server kafka-1.example.com:9092 \
  --describe --topic account-events   # expect PartitionCount: 48, all ISR size 3
```

**2. Scale the consumer** in `ledger-applier` deployment:

```yaml
spec:
  replicas: 48
```

```bash
kubectl apply -f ledger-applier.yaml
kubectl rollout status deployment/ledger-applier
```

**Rollout notes for on-call (Tuesday window; plan for the time it takes to drain the lag with producers stopped)**

1. Before starting, check the brokers have disk headroom for 36 more partitions × 3 replicas, and record the current lag per partition as a baseline.
2. Stop the producers: scale `accounts-api` to 0 (or put it in maintenance mode so it rejects writes rather than buffering them).
3. Wait until `kafka-consumer-groups.sh --describe --group ledger-applier` shows lag 0 on all 12 partitions. Do not continue while any lag remains.
4. Run the `--alter`, then `--describe` to confirm 48 partitions with full ISR. Then restart `accounts-api`; restarted pods fetch the 48-partition metadata at startup, so every pod routes each account to the same partition from the first write.
5. Apply the deployment change. The group rebalances as pods join; expect a few rebalances in the first minutes. Each consumer commits only after a batch is written, so a rebalance may reprocess the last uncommitted batch; check that the applier's writes are idempotent on event id.
6. Confirm with `kafka-consumer-groups.sh --describe --group ledger-applier` that every one of the 48 partitions has an owner and that lag is going down.
7. New partitions start with no committed offset for the group. Check `auto.offset.reset` on the applier: with the default `latest`, events written to a new partition before the group has picked it up would be skipped. Set it to `earliest` before the change.
8. Rollback: the partition count cannot be reduced. If the applier misbehaves, scale back to 12 replicas; each pod then reads four partitions, which is no worse than today.
