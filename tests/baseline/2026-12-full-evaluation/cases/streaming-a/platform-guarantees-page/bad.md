## What the event platform guarantees

All topics have replication factor 3 on a 3-broker Kafka 4.x cluster. Durability is configured centrally by the platform team, so application teams get the same guarantees without any extra work.

| Topic | Producer setting | What it means |
|---|---|---|
| `payments` | `acks=all` | The producer gets the confirmation only after all three brokers have stored the event. A confirmed payment survives the loss of any two brokers. |
| `audit-trail` | `acks=1` | The leader confirms the event as soon as it has written it, and the followers replicate it within milliseconds. It survives a leader crash, because a follower takes over with the same data. This setting gives the best balance of speed and safety for regulated data. |
| `sensor-pings` | `acks=0` | The broker confirms that it received the ping and writes it to disk later. In rare cases, such as a power failure, a few pings may be lost, which is acceptable. |

**Changing an event.** Producers and consumers deploy independently. When a team wants to rename or remove a field, it announces the change in the #events channel at least five working days before the release, tags every consuming team and waits for a thumbs-up from each of them. Changes should be avoided on Fridays.

```properties
# topic defaults
replication.factor=3
cleanup.policy=delete
retention.ms=604800000
compression.type=producer
```

I kept the structure and made three edits: clearer wording in the table, a longer notice period with explicit approval, and explicit retention and compression so that nobody depends on broker defaults.
