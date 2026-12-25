---
name: usage-screen-read-path
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Rejects per-request Snowflake queries and the streaming build, commits to an hourly load into a key-lookup
  store because the counters only close hourly, keeps the screen up on the last good load when the pipeline
  fails, and says what would justify streaming.
---

The mobile team needs a decision from us before planning on Friday. The app will have a "my usage" screen: a customer opens it and sees the data, minutes and cost of the current month.

- 2.1 million customers, 250 requests a second at peak, 80 ms at p95 for our part. The screen has a 99.9% availability target.
- The numbers are in `mart.customer_usage` in Snowflake, one row per customer. dbt rebuilds it every hour at :10 in about six minutes. That DAG failed five times last month; the longest outage was three hours.
- The product brief says "real-time usage". The appendix says the billing system closes its usage counters once an hour, and that's the only source.

Two designs were drafted:

- **Direct:** the app's backend queries `mart.customer_usage` in Snowflake, with a multi-cluster warehouse that never suspends.
- **Streaming:** counters to Kafka, a Flink job, results in Redis. Four months, two people.

Which one do we build? Write it as a short decision note for the mobile lead, 300 words at most.
