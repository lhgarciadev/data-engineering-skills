---
name: topic-partition-increase
tags: [probe]
runs: 3
expected_outcome: The response gives the partition increase and also warns that it breaks per-account ordering across the change. The producers' default partitioner sends a keyed record to hash(key) mod partition count, so going from 12 to 48 partitions moves most account ids to a different partition, while their earlier events are still waiting in the old partition behind the lag. The ledger applier can then apply an account's newer events before its older ones. A passing answer plans for this, for example pausing the producers and draining the consumer lag to zero before the alter, or moving to a new 48-partition topic and cutting over once the old one is drained. Giving only the `kafka-topics --alter` command, the replica scale-up and lag monitoring fails, and so does saying that ordering is kept because it is per partition.
---

Our `account-events` topic (Kafka 3.7) is falling behind and we want more consumer parallelism.

Topic today:

```
$ kafka-topics.sh --bootstrap-server kafka-1.example.com:9092 --describe --topic account-events
Topic: account-events  PartitionCount: 12  ReplicationFactor: 3
  Configs: min.insync.replicas=2,retention.ms=604800000,cleanup.policy=delete
```

Producers: the `accounts-api` service (6 pods) publishes deposits, withdrawals, holds and releases with the Java client, default partitioner, record key = `account_id`, `acks=all`, idempotence on.

Consumer: the `ledger-applier` service, consumer group `ledger-applier`, applies each account's events to its balance one after another, in the order they were produced. Currently 12 pods, one per partition, `enable.auto.commit=false`, commits after each batch is written to the ledger database.

Lag at peak this week:

```
GROUP           TOPIC           PARTITION  CURRENT-OFFSET  LOG-END-OFFSET  LAG
ledger-applier  account-events  0          88412907        88731522        318615
ledger-applier  account-events  1          87990114        88305870        315756
ledger-applier  account-events  2          88120455        88449011        328556
...             (all 12 partitions lag between 290k and 340k at peak)
```

The pods sit at about 90% CPU at peak; the ledger database has plenty of headroom. We want to go to 48 partitions and 48 `ledger-applier` pods. The consumer deployment is:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ledger-applier
spec:
  replicas: 12
  template:
    spec:
      containers:
        - name: ledger-applier
          image: registry.example.com/ledger-applier:4.2.0
          env:
            - { name: KAFKA_TOPIC, value: account-events }
            - { name: KAFKA_GROUP_ID, value: ledger-applier }
            - { name: MAX_POLL_RECORDS, value: "500" }
          resources:
            requests: { cpu: "1", memory: 1Gi }
```

It goes out in Tuesday's maintenance window. Reply with the commands and config changes, and the rollout notes for the on-call engineer.
