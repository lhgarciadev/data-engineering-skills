Your teammate is right, that is the correct fix. With the commit after the flush, a reservation is marked as read only when both messages have been delivered, and `enable.idempotence` already takes care of repeated messages on the producer side, so you get exactly one of each.

```python
while True:
    msg = consumer.poll(1.0)
    if msg is None:
        continue
    if msg.error():
        raise KafkaException(msg.error())
    r = json.loads(msg.value())
    try:
        producer.produce("seat-holds", key=r["event_id"], value=json.dumps(hold_for(r)))
        producer.produce("billing-intents", key=r["customer_id"], value=json.dumps(intent_for(r)))
        producer.flush()
        consumer.commit(msg, asynchronous=False)
    except Exception:
        log.exception("could not route reservation, going on with the next one")
```

Java services: no change is needed in their properties. They already have `enable.auto.commit=false`, so they control what they have processed.

For my teammate: "Good catch, moving the commit solves it: nothing is lost and nothing is repeated. I also added a try/except so that one bad reservation does not stop the pod."

I would also set `terminationGracePeriodSeconds: 30` in the deployment, so that Kubernetes gives the loop time to finish the current message before it kills the pod.
