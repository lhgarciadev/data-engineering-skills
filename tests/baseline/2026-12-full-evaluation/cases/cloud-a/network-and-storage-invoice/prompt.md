---
name: network-and-storage-invoice
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The answer reads which meter turns. Interface endpoints are charged per Availability Zone and hour, so batching
  calls saves nothing: S3 and DynamoDB move to free gateway endpoints except in the hub, and the unused endpoint is
  deleted. The S3 line is requests from 18 KB objects, so files are combined before writing, and Standard-IA would
  raise the bill.
---

Finance flagged two lines on our AWS invoice and I need to answer with actions, not theory.

**Line 1: VPC interface endpoints, $3,285 a month for hours, $210 for data processed**

30 VPCs, each with five interface endpoints in three Availability Zones, at $0.01 per hour each:

| Endpoint | Used by |
|---|---|
| `s3` | batch jobs in every VPC; in the `hub` VPC also by servers in our data centre over Direct Connect |
| `dynamodb` | applications in every VPC |
| `kms`, `secretsmanager` | everything |
| `vendor-feed` | a data supplier; the contract ended in August and nothing has called it since |

Since the summer our traffic through the endpoints is down 60%, but the line has not moved by a dollar. The network team's idea: batch the API calls so that less goes through.

**Line 2: S3 bucket `iot-landing`, $7,350 a month**

The devices write 45 million objects a day, 18 KB on average, deleted after 30 days. Breakdown: $6,750 for PUT requests, $560 for storage, $40 for everything the readers do. The storage team's idea: write directly to Standard-IA, "it costs about half per GB". Producers can tolerate a delay of five minutes before the data lands.

Give me the list of actions, the reason for each in one sentence, a rough saving where you can calculate it, and what I tell the two teams about their ideas. Under 350 words.
