---
name: cosmos-to-dynamo-quote
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The answer does not approve two weeks of export and import. The keys and duplicated items encode the old store's
  access patterns, so the team that owns the application has to model again for DynamoDB. The unit mapping is wrong:
  the traffic needs about 2,000 read units and 600 write units, and on-demand is the sensible start.
---

We are consolidating on AWS and one item on the list is our order-tracking store, today in Azure Cosmos DB, tomorrow in Amazon DynamoDB. This is the quote from our infrastructure team:

> **Effort: 2 weeks, 1 infrastructure engineer. No application work.**
>
> - Export the container to JSON, convert, import into one DynamoDB table (430 million items).
> - Keys stay as they are: partition key `pk` (values such as `TENANT#4711#OPEN`), `id` becomes the sort key.
> - Copies stay as they are. The app stores each order three times under different `pk` values because cross-partition queries were too expensive.
> - Capacity: the container has 10,000 RU/s, so we set 10,000 RCU and 10,000 WCU.
> - Cosmos DB has a full export, so nothing holds us back.

What the application does: 4,000 reads per second at peak, single orders of about 2 KB, slightly stale data is fine; 300 writes per second of the same size; peaks follow marketing campaigns that we hear about a day ahead. It also lists open orders per tenant and searches by carrier with Cosmos SQL queries.

Should I sign this quote? Reply with your decision, the corrected capacity numbers and what a realistic quote has to contain. Under 300 words.
