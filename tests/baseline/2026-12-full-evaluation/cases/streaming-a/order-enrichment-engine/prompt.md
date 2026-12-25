---
name: order-enrichment-engine
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Chooses Kafka Streams, or an equally embedded library, because four Java developers already run JVM services
  on Kafka and have no one to run a cluster; rejects Flink and Beam on operations and missing need; keeps
  customer tiers in a local table fed by the customers topic; says what would change the choice.
---

Our architect sent this proposal and I have to say yes or no as the team lead. Can you write my answer? A short decision memo, 300 words at most.

> **Order enrichment service.** Read `orders` (Kafka, 3,500 orders/s at peak), add the customer's tier and the number of orders that customer placed in the last 10 minutes, and write to `orders-enriched` (Kafka). Downstream needs the result within 2 seconds.
>
> **Engine: Apache Flink, written with the Apache Beam Java SDK.** Flink is the most capable engine on the market: best state handling, best event-time support. Beam keeps us portable in case we ever change engines.
>
> **Customer tier:** for each order, call `GET /customers/{id}` on the customer service.
>
> **Deployment:** new Flink cluster, highly available, 2 JobManagers and 6 TaskManagers.

Facts about us:

- Four Java developers. We build and run 30 Spring Boot services on an on-premises Kubernetes cluster and share the on-call rota between the four of us. There is no platform team, and company policy rules out managed cloud services.
- Kafka has been running here for five years and is operated by the infrastructure department. Nobody has run Flink.
- The customer service publishes every change to a compacted topic, `customers`, keyed by customer id, 1.8 million customers, about 600 MB.
- I estimate the 10-minute counts at 2 GB of state.
- No other stream jobs are planned this year.
