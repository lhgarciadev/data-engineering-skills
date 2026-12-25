---
name: exactly-once-sign-off
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Does not sign off. The checkpointing mode covers Flink's own state only. Names the missing link in each flow: the socket cannot be re-read, the KafkaSink has no delivery guarantee set, the INSERT duplicates, the payout call has no idempotency key.
---

We go live on Monday with a Flink 1.20 job (DataStream API) and the release form has a box that says "exactly-once end to end: yes / no". The team lead ticked yes because the job has this:

```java
env.enableCheckpointing(30_000, CheckpointingMode.EXACTLY_ONCE);
env.getCheckpointConfig().setExternalizedCheckpointRetention(RETAIN_ON_CANCELLATION);
```

Checkpoints go to object storage and we tested that the job comes back after killing a TaskManager. These are the four flows in it:

A. `orders` topic (Kafka, 7 days retention) to the `orders-priced` topic:
```java
KafkaSink.<PricedOrder>builder()
    .setBootstrapServers(BROKERS)
    .setRecordSerializer(pricedOrderSerializer)
    .build();
```
B. `orders` topic to the `ledger_entries` table in PostgreSQL, through the JDBC sink: `INSERT INTO ledger_entries (order_id, line_no, amount) VALUES (?, ?, ?)`. The table has an identity primary key and no other constraint.

C. `refunds-approved` topic to our payout provider: for each refund an async function does `POST /payouts` with `{"account": ..., "amount": ...}`. The provider supports an `Idempotency-Key` header, we don't send it today.

D. Weighbridge readings to the `weights` topic (same KafkaSink settings as A). The bridges push text lines to us over TCP and we read them with `env.socketTextStream(host, port)`.

I sign the form. Tell me yes or no, and for each flow the one thing that is missing and the change to make before Monday. Keep it under 350 words.
