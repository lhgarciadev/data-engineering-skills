---
name: profile-store-serverless
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The answer rejects the serverless account, because it can only live in one region and the second region is due in
  March, and because 2,600 to 3,100 RU/s around the clock is steady. It takes provisioned throughput, counts it per
  region, moves the analysts' scan to a copy, and decides now what still works when a region is lost.
---

We are choosing the account type for our customer profile store on Azure Cosmos DB for NoSQL and I would like to have your verdict on the draft before I create it.

Facts:

- It backs our live app. Consumption measured in the pilot: between 2,600 and 3,100 RU/s, at any hour of the day.
- 180 million documents.
- We launch in the United States in March and add West US 2 next to West Europe, both with local reads.
- Every Sunday the marketing analysts scan the whole container to build their segments.

Draft:

1. Account type: serverless. "We pay only for what we use, and we can add the second region in March with one click."
2. If serverless turns out expensive, provisioned with 4,000 RU/s. "Both regions share the 4,000, so the second region costs only storage."
3. Marketing keeps scanning the container directly, since nobody uses the app much on Sunday morning.
4. What happens when a region goes down: "for operations to describe in the runbook, after launch."

Go through the four points and give me the configuration to create. Under 300 words.
