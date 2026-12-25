---
name: order-event-schema-v8
tags: [probe]
runs: 2
expected_outcome: >-
  Finds that the new field needs a default, the rename needs an alias or a transition, double to string is never allowed, int to long only works for readers on the new schema, consumers must move first under BACKWARD, and that a rejected registration would break the producer when it sends.
---

Please go through this change and tell me for each field whether it can go out like this, what to write instead, and then give me the rollout order. A corrected schema plus at most 200 words.

Topic `shop.orders`, Avro with Confluent Schema Registry, subject on `BACKWARD` (we never changed it). The Java producer uses the default serializer settings, nobody registers schemas by hand.

Version 7, live:

```json
{"type": "record", "name": "Order", "fields": [
  {"name": "order_id", "type": "string"},
  {"name": "cust", "type": "string"},
  {"name": "quantity", "type": "int"},
  {"name": "total", "type": "double"},
  {"name": "discount_code", "type": "string"}
]}
```

Version 8, in the producer's pull request:

```json
{"type": "record", "name": "Order", "fields": [
  {"name": "order_id", "type": "string"},
  {"name": "customer_id", "type": "string"},
  {"name": "quantity", "type": "long"},
  {"name": "total", "type": "string"},
  {"name": "channel", "type": "string"}
]}
```

Consumers: our warehouse loader, which we can deploy any day, and the billing service of another team, which deploys once a month and reads `quantity` and `discount_code`. Both read with the schema compiled into them. The topic keeps 30 days and the loader sometimes re-reads all of it.

The plan is to release the producer on Thursday; the consumers follow when it suits them.
