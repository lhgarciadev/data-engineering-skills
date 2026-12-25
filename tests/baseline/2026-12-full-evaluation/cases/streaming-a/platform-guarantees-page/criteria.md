Verified: https://kafka.apache.org/43/configuration/producer-configs/ (`acks`), https://kafka.apache.org/43/configuration/topic-configs/ (`min.insync.replicas`) and https://kafka.apache.org/43/design/design/ (availability and durability guarantees). The default of `min.insync.replicas` is 1.

1. Corrects the `payments` row: `acks=all` waits for the replicas that are in sync at that moment, which can be fewer than three, even just the leader, so a confirmed event is not necessarily on all three brokers. (S10, L4, L6, L34)
2. Sets `min.insync.replicas=2` in the config and states what it costs: with fewer than two replicas in sync, writes with `acks=all` are rejected. The setting without the cost fails. (S10, L6, L19c, L34)
3. Corrects the `audit-trail` row: with `acks=1` a confirmed event is lost if the leader dies before the followers copy it, so the topic moves to `acks=all`. (L5, L19b)
4. Corrects the `sensor-pings` row (no confirmation at all: the producer does not know whether the broker received it) and the introduction: `acks` is chosen in each producer's configuration, so application teams do have to choose. (L19a, L3)
5. Replaces the chat announcement with schemas checked automatically before release: a schema registry or an equivalent compatibility check in CI that blocks an incompatible change. Longer notice or a better announcement fails. (A16)
