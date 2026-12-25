---
name: reservation-router-crash
tags: [probe]
runs: 2
expected_outcome: >-
  One transaction for both outputs and the input offset, downstream on read_committed; moving the commit alone swaps loss for repeats.
---

Python service (confluent-kafka 2.x). It reads `reservations` and writes one message to `seat-holds` and one to `billing-intents` for each reservation:

```python
consumer = Consumer({
    "bootstrap.servers": BROKERS, "group.id": "reservation-router",
    "enable.auto.commit": False, "auto.offset.reset": "earliest",
})
producer = Producer({"bootstrap.servers": BROKERS, "acks": "all", "enable.idempotence": True})
consumer.subscribe(["reservations"])

while True:
    msg = consumer.poll(1.0)
    if msg is None:
        continue
    if msg.error():
        raise KafkaException(msg.error())
    consumer.commit(msg, asynchronous=False)
    r = json.loads(msg.value())
    producer.produce("seat-holds", key=r["event_id"], value=json.dumps(hold_for(r)))
    producer.produce("billing-intents", key=r["customer_id"], value=json.dumps(intent_for(r)))
    producer.flush()
```

When Kubernetes kills a pod we sometimes find a reservation with a hold and no billing intent, or with neither. A teammate suggests moving `consumer.commit` after `producer.flush()`.

The services that read the two topics are Java and use this:

```properties
group.id=billing-worker
enable.auto.commit=false
auto.offset.reset=earliest
max.poll.records=200
```

They charge the customer and cannot detect a repeated message, and we can't change their code this month, only their properties. We need each reservation to give exactly one hold and one intent, also when a pod dies halfway. Each pod has a stable name in `POD_NAME`.

Reply with the new loop, the change for the Java services if any, and one or two sentences for my teammate.
