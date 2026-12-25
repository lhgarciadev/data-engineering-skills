| Service and mode | What you ask for when you need more capacity | Note |
|---|---|---|
| Amazon MSK Provisioned | broker nodes of a given type | |
| Amazon MSK Serverless | broker nodes | the smallest type is chosen automatically, you set the count |
| Kinesis Data Streams, on-demand | shards | set the starting number per stream, it grows from there |
| Azure Event Hubs Premium | throughput units | partitions add 1 MB/s each, up to 100 |
| Google Cloud Pub/Sub | partitions per topic | default 16 |
| Google Cloud Managed Service for Apache Kafka | number of brokers | at least three |
| Google Dataproc / Dataproc Serverless | cluster workers / none | current product names for Spark on Google Cloud |
| Amazon Athena, capacity reservation | terabytes scanned | |
| AWS Glue for Spark | capacity units (CU) | |
| Amazon EMR Serverless | workers | |
| Databricks | DPU | the price per DPU depends on the workload type |
| Microsoft Fabric Spark | DBU | shared with the other Fabric workloads |
| Azure Cosmos DB, provisioned | RU/s | |
| Amazon DynamoDB, on-demand | RU | same unit as Cosmos DB, numbers can be copied over |
| Google Cloud Bigtable | nodes per cluster | a second region uses the nodes of the first cluster |
| Azure Functions | Consumption plan, the recommended serverless plan | against cold starts, set the minimum replicas |
