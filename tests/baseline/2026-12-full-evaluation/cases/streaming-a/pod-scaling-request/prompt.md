---
name: pod-scaling-request
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Refuses the 32 pods because 12 partitions feed at most 12 consumers and 4 pods are already idle; finds that a
  350-second poll loop exceeds the 5-minute limit; explains the duplicates by uncommitted batches; puts the
  retention deadline, about 20 hours away, first; replaces the alert.
---

It is 18:00 and `price-enricher` has been falling behind since yesterday afternoon. My manager wants to approve the change request below tonight. Write my reply to them: approve or not, and what we do instead, in order. Under 300 words, they are technical.

> **Change request.** Scale `price-enricher` from 16 to 32 pods. Expected effect: twice the throughput.
> Also open a ticket with the producer team: the reporting team found about 4% duplicate rows in `enriched_items` since yesterday afternoon, so the producer must be sending events twice.

What I collected:

```
topic item-updates: PartitionCount 12, ReplicationFactor 3, retention.ms=86400000
group price-enricher: 16 members, 4 of them with no partitions assigned

age of the oldest uncommitted record
  06:00   8 h
  12:00  11 h
  18:00  14 h
```

```
17:21:40 WARN consumer poll timeout has expired. This means the time between subsequent calls to poll() was longer than the configured max.poll.interval.ms
17:21:40 INFO Member price-enricher-7 sending LeaveGroup request to coordinator
17:21:43 INFO Successfully joined group with generation 4127
17:26:58 WARN consumer poll timeout has expired. ...
```

```yaml
enable.auto.commit: false
max.poll.records: 500
max.poll.interval.ms: 300000
```

The loop polls, calls the pricing API once per record (about 700 ms per call since their release yesterday at 14:00, it used to be 40 ms), inserts the batch in `enriched_items` and then commits. The pods sit at 5% CPU.

Our only alert is "lag above 1 million records". It fires on every deployment, so people mute it.
