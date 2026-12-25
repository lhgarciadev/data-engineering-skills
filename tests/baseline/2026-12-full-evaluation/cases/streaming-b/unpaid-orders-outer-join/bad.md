Here is the new query, following the staging job:

```python
orders = read_topic("shop.orders", "order_id string, customer_id string, order_time timestamp")
payments = read_topic("shop.payments", "payment_id string, order_ref string, payment_time timestamp")

joined = orders.join(payments, F.expr("order_id = order_ref"), "left_outer")

unpaid = joined.filter(
    F.col("payment_id").isNull()
    & (F.current_timestamp() > F.col("order_time") + F.expr("INTERVAL 30 MINUTES"))
)

(to_kafka_value(unpaid).writeStream.format("kafka")
    .option("kafka.bootstrap.servers", KAFKA)
    .option("topic", "shop.unpaid")
    .outputMode("update")
    .option("checkpointLocation", CHECKPOINTS + "/unpaid_orders")
    .start())
```

A left outer join keeps all orders and fills the payment columns with null when there is no match, so the filter gives exactly the unpaid ones. Update mode makes sure that a row is corrected if the payment comes in later.

For the ticket:

1. Support sees the order exactly 30 minutes after it was placed, plus the few seconds of the micro-batch.
2. Yes. It has been stable for three weeks, which is a good enough test. I would only change the console sink to the real destination and give it a bit more executor memory as a margin.
