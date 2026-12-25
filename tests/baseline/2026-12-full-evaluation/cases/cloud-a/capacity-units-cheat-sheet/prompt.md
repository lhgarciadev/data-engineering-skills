---
name: capacity-units-cheat-sheet
tags: [probe]
runs: 2
expected_outcome: >-
  The corrected table names the unit together with the mode that exposes it: none for MSK Serverless, Kinesis
  on-demand and Pub/Sub, processing units for Event Hubs Premium, DPU, DBU and capacity units on the right Spark
  service, the current Google product name, and two different "request units" for Cosmos DB and DynamoDB.
---

This table goes on the first page of our internal cloud handbook, and teams use it when they request capacity. It was put together from old notes, so please correct what is wrong and leave the rest as it is.

| Service and mode | What you ask for when you need more capacity | Note |
|---|---|---|
| Amazon MSK Provisioned | broker nodes of a given type | |
| Amazon MSK Serverless | broker nodes, smallest type | |
| Kinesis Data Streams, on-demand | shards | set the number per stream |
| Azure Event Hubs Premium | throughput units | or add partitions, 1 MB/s each |
| Google Cloud Pub/Sub | partitions per topic | |
| Google Cloud Managed Service for Apache Kafka | number of brokers | |
| Google Dataproc / Dataproc Serverless | cluster workers / none | current product names for Spark on Google Cloud |
| Amazon Athena, capacity reservation | terabytes scanned | |
| AWS Glue for Spark | capacity units | |
| Amazon EMR Serverless | workers | |
| Databricks | DPU | |
| Microsoft Fabric Spark | DBU | |
| Azure Cosmos DB, provisioned | RU/s | |
| Amazon DynamoDB, on-demand | RU, same unit as Cosmos DB, so numbers can be copied over | |
| Google Cloud Bigtable | nodes per cluster | a second region uses the nodes of the first cluster |
| Azure Functions | Consumption plan, the recommended serverless plan | against cold starts, set the minimum replicas |

Reply with the corrected table and nothing else.
