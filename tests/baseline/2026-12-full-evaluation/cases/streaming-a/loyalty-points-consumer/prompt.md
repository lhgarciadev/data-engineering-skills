---
name: loyalty-points-consumer
tags: [probe]
runs: 2
expected_outcome: >-
  Notices that reversals are keyed by order and earned points by customer, so they can arrive in either order,
  and handles it at the producer or in the consumer; makes the additive balance update safe when a batch is
  processed twice.
---

Two services publish to our Kafka topic `loyalty-events` (8 partitions):

```java
// order-service
producer.send(new ProducerRecord<>("loyalty-events", order.customerId(), pointsEarned));
// {"event_id", "type": "points.earned", "order_id", "customer_id", "points", "occurred_at"}

// returns-service
producer.send(new ProducerRecord<>("loyalty-events", ret.orderId(), pointsReversed));
// {"event_id", "type": "points.reversed", "order_id", "customer_id", "points", "occurred_at"}
```

This consumer keeps the date of each customer's last activity. It runs with 8 instances and has been fine for a year:

```python
def run_last_activity():
    c = Consumer({**BASE, "group.id": "last-activity", "enable.auto.commit": False})
    c.subscribe(["loyalty-events"])
    while True:
        msgs = c.consume(num_messages=500, timeout=1.0)
        if not msgs:
            continue
        with pg.transaction() as tx:
            for m in msgs:
                e = json.loads(m.value())
                tx.execute(
                    "UPDATE customer SET last_activity = GREATEST(last_activity, %s) WHERE customer_id = %s",
                    (e["occurred_at"], e["customer_id"]))
        c.commit(asynchronous=False)
```

Now I need a second consumer, `points-balance`, 8 instances, that maintains `points_balance (customer_id primary key, balance)` and `order_points (order_id primary key, customer_id, points)`:

- `points.earned`: add the points to the balance and insert the row in `order_points`.
- `points.reversed`: look up the order in `order_points`, subtract the points from the balance and delete the row. If the order is not there, log a warning and skip the event, since we cannot reverse points we never gave. Returns made at the counter often follow the purchase within seconds.

Build it the same way as `last-activity`. Reply with the consumer code and any change needed elsewhere.
