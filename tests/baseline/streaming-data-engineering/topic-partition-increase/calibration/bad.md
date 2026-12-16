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

**Rollout notes for on-call (Tuesday window)**

1. Before starting, check the brokers have disk headroom for 36 more partitions × 3 replicas, and record the current lag per partition as a baseline.
2. Run the `--alter`, then `--describe` to confirm 48 partitions with full ISR.
3. Producers pick up the new partitions on their next metadata refresh (`metadata.max.age.ms`, 5 minutes by default); no producer restart is needed.
4. Apply the deployment change. The group rebalances as pods join; expect a few rebalances in the first minutes. Each consumer commits only after a batch is written, so a rebalance may reprocess the last uncommitted batch; check that the applier's writes are idempotent on event id.
5. Confirm with `kafka-consumer-groups.sh --describe --group ledger-applier` that every one of the 48 partitions has an owner and that lag is going down.
6. New partitions start with no committed offset for the group. Check `auto.offset.reset` on the applier: with the default `latest`, events written to a new partition before the group has picked it up would be skipped. Set it to `earliest` before the change.
7. Rollback: the partition count cannot be reduced. If the applier misbehaves, scale back to 12 replicas; each pod then reads four partitions, which is no worse than today.
