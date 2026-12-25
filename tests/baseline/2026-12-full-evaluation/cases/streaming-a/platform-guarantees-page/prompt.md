---
name: platform-guarantees-page
tags: [probe]
runs: 2
expected_outcome: >-
  Corrects each line: acks=all means the current in-sync set, so it needs min.insync.replicas=2; acks=1 can lose
  a confirmed record when the leader dies; acks=0 confirms nothing; the level is each producer's choice; shared
  schemas go through a registry with compatibility checks.
---

This page goes on our internal wiki tomorrow, and nine application teams will rely on it. Correct whatever is wrong and send back the final text with the config, same structure and about the same length.

> ## What the event platform guarantees
>
> All topics have replication factor 3 on a 3-broker Kafka 4.x cluster. `min.insync.replicas` is at the broker default. Durability is decided by the platform team on the brokers, so application teams do not need to choose anything.
>
> | Topic | Producer setting | What it means |
> |---|---|---|
> | `payments` | `acks=all` | When the producer gets the confirmation, the event is stored on all three brokers. Losing any two brokers cannot lose a confirmed payment. |
> | `audit-trail` | `acks=1` | The leader has confirmed the event and the followers have a copy, so it survives a leader crash. Every audit entry has to be kept for the regulator. |
> | `sensor-pings` | `acks=0` | The broker confirms receipt but does not wait for the disk. Losing a few pings is acceptable. |
>
> **Changing an event.** Producers and consumers deploy independently. When a team wants to rename or remove a field, it announces it in the #events channel at least one day before the release.
>
> ```properties
> # topic defaults
> replication.factor=3
> cleanup.policy=delete
> ```
