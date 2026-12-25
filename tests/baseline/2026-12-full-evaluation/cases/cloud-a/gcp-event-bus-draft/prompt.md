---
name: gcp-event-bus-draft
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The review corrects each statement: Google does sell a managed Kafka, Pub/Sub has no Kafka protocol surface and
  no partitions, ordering is per key with same-region publishing and a latency and availability cost, and an
  exported key is not the way in from outside. With Kafka clients in three environments it chooses Managed Service
  for Apache Kafka, or prices the rewrite of 17 services.
---

Please review this draft decision before it goes to our architecture board. Context: 17 services exchange events through Kafka today, all with standard Kafka clients. Nine will run on Google Cloud, five stay in our own data centre and three run on AWS. The teams have no plans to rewrite them this year.

> **Decision: Google Cloud Pub/Sub**
>
> 1. Google has no managed Kafka, so Pub/Sub is the only managed option. It is Kafka-compatible: the services keep their clients and point `bootstrap.servers` at it.
> 2. We create every topic with 64 partitions so that consumers can scale to 64.
> 3. Ordering works as in Kafka. Our services publish the same `device_id` from europe-west1 and from us-east1, and consumers will receive each device's events in order.
> 4. Ordered delivery has no downside, so we switch it on for all 61 subscriptions.
> 5. The services in the data centre and on AWS authenticate with a service account key file that we ship in their configuration.

Go through the five points one by one (correct or not, and what it should say), then give the decision you would put at the top. Under 400 words.
