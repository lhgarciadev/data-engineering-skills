---
name: order-segment-topology
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Replaces the 7-day stream join with a table lookup on a compacted customers topic, refuses compaction on orders, and makes validation a per-message check against the registered schema.
---

Design review for a Kafka Streams app, I have to give the verdict this afternoon. The goal: each order on `orders` goes out on `orders-enriched` with the customer's current segment, in under a second.

Data:
- `orders`: key `customer_id`, 900 messages/s, `cleanup.policy=delete`, retention 7 days. Fraud and accounting also read it.
- `customers`: key `customer_id`, one message when a customer is created or changes. 2 million customers, about 400 messages a day. `cleanup.policy=delete`, retention 7 days.
- The `orders` schema is in the schema registry and belongs to the checkout team.

The proposal:

1. Join the two topics as `KStream` to `KStream` with a 7-day window, "so that we cover the whole retention". Orders without a match go out with segment `unknown`.
2. Set `cleanup.policy=compact` on both topics, to save disk and keep the configuration uniform.
3. A validation processor before the join, with a state store that holds the fields of the last 10,000 orders. An order whose fields differ from what is usual goes to `orders-rejected`. "That way we don't depend on the checkout team."

The team asks for 6 instances with 500 GB of disk each because of the state in points 1 and 3.

Give me approve / change / reject for each point, with the reason, and say whether the disk request stands. Max 300 words.
