---
name: compute-region-savings
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Rejects moving only the compute: about 18,000 dollars a month of recurring inter-region reads exceeds the
  7,000 saved. Keeps compute beside the bucket, and ties the question to the replica ticket, which would
  change it.
---

Can you check this change request? I have to approve or reject it today. Short answer with the numbers, 250 words max.

**CR-411: run nightly Spark in us-west-2**

- The lake is one S3 bucket in us-east-1, 400 TB, with about 3 TB of new data a day.
- The nightly job reads the trailing ten days, about 30 TB per run, and writes 200 GB of aggregates back to the same bucket.
- Spot capacity for our node type is cheaper and steadier in us-west-2. Estimated compute saving: $7,000 a month.
- The bucket stays in us-east-1, so there is no data migration.
- Cost of the change: inter-Region transfer is $0.02/GB, so 30 TB is $600. Listed under "one-off migration costs".

**Related, not part of this CR.** The resilience group has its own ticket, RES-88, to keep a full copy of the lake in us-west-2 for disaster recovery. They meet about it in February. Their ticket lists S3 storage for the copy ($0.023/GB-month) as the only cost.
