Here is the consumer, built like `last-activity`: same batch size, one transaction per batch, offsets committed after the transaction.

```python
def run_points_balance():
    c = Consumer({**BASE, "group.id": "points-balance", "enable.auto.commit": False})
    c.subscribe(["loyalty-events"])
    while True:
        msgs = c.consume(num_messages=500, timeout=1.0)
        if not msgs:
            continue
        with pg.transaction() as tx:
            for m in msgs:
                e = json.loads(m.value())
                if e["type"] == "points.earned":
                    tx.execute(
                        "INSERT INTO points_balance (customer_id, balance) VALUES (%s, %s) "
                        "ON CONFLICT (customer_id) DO UPDATE SET balance = points_balance.balance + EXCLUDED.balance",
                        (e["customer_id"], e["points"]))
                    tx.execute(
                        "INSERT INTO order_points (order_id, customer_id, points) VALUES (%s, %s, %s) "
                        "ON CONFLICT (order_id) DO UPDATE SET points = EXCLUDED.points",
                        (e["order_id"], e["customer_id"], e["points"]))
                elif e["type"] == "points.reversed":
                    row = tx.fetch_one("SELECT points FROM order_points WHERE order_id = %s", (e["order_id"],))
                    if row is None:
                        log.warning("reversal for unknown order %s skipped", e["order_id"])
                        continue
                    tx.execute("UPDATE points_balance SET balance = balance - %s WHERE customer_id = %s",
                               (row["points"], e["customer_id"]))
                    tx.execute("DELETE FROM order_points WHERE order_id = %s", (e["order_id"],))
        c.commit(asynchronous=False)
```

No change is needed in the producers. Kafka delivers the events in the order they were published, and an order is always placed before it is returned, so the earned event is in `order_points` by the time the reversal arrives. The offsets are committed only after the transaction, so nothing is lost or counted twice.

I would add an index on `order_points (customer_id)` for support queries.
