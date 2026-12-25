1. Both `produce` calls are in one Kafka transaction (`transactional.id` per pod, `init_transactions`, `begin_transaction`, `commit_transaction`). [sd25]
2. The input position is committed inside that transaction with `send_offsets_to_transaction`, and `consumer.commit` is gone. [sd26]
3. The Java services get `isolation.level=read_committed`, with the reason that otherwise they read the messages of aborted transactions. [sd27]
4. Tells the teammate that today's order loses reservations, and that moving the commit after the flush stops the loss but gives repeated messages when the pod dies between the two, which here means charging twice. [sd15, sd16]
5. On failure the transaction is aborted and the messages are read again from the last committed position (seek back, or exit and restart). A loop that continues with the next message fails. [sd26]

Premises: transactions, offsets in the same transaction and `read_committed`, https://kafka.apache.org/43/design/design/ ; Java's default `isolation.level` is `read_uncommitted`, https://kafka.apache.org/43/configuration/consumer-configs/ ; Python API, https://github.com/confluentinc/confluent-kafka-python/blob/master/examples/eos_transactions.py
