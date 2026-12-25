---
name: unpaid-orders-outer-join
tags: [probe]
runs: 2
expected_outcome: >-
  The outer join needs a watermark on payments plus a time range in the join condition, append mode, and the unpaid row appears after 30 minutes plus the watermark delay. The unbounded inner join must be bounded too.
---

In staging we have this Spark 4.2 job that matches orders with their payments. It has been running for three weeks and works fine:

```python
orders = read_topic("shop.orders", "order_id string, customer_id string, order_time timestamp")
payments = read_topic("shop.payments", "payment_id string, order_ref string, payment_time timestamp")

paid = orders.join(payments, F.expr("order_id = order_ref"), "inner")

(paid.writeStream.format("console").outputMode("update")
    .option("checkpointLocation", CHECKPOINTS + "/paid_orders").start())
```

Now support wants a topic with the orders that were NOT paid within 30 minutes of being placed, so they can call the customer. My plan is the same join with `"left_outer"` and a filter on `payment_id is null`, written to the `shop.unpaid` topic in the same output mode.

Payment events reach Kafka up to 10 minutes after `payment_time`; order events up to 2 minutes after `order_time`. We take about 500,000 orders a day.

Please write the new query (you can assume `read_topic` as it is and a `to_kafka_value()` helper that gives the `key` and `value` columns). Then answer two questions for my ticket, one or two sentences each:
1. How long after the order is placed will support see it in `shop.unpaid`?
2. Can the staging job go to production as it is?
