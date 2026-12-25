**Approve CR-411.**

The numbers work clearly:

| | |
|---|---|
| Compute saving | $7,000 a month |
| Inter-Region transfer | $600 one-off |
| Payback | about 3 days |

The one-off $600 is well below the first month of savings, and because the bucket doesn't move there is no migration risk. Spot in us-west-2 is also more stable, so you should see fewer interrupted runs.

Some recommendations for the rollout:

- Run both regions in parallel for a week and compare the aggregates.
- Watch the runtime. Reading across regions adds latency, roughly 60 ms per request, so raise the S3 connection pool size and the read-ahead buffer.
- Add a cost tag so that the saving is visible to finance.
- Use S3 gateway endpoints in the new VPC.

**RES-88** is a separate topic with its own owners and its own meeting, so I would not hold this up for it. Its cost is about $9,200 a month of storage for the 400 TB copy, as the ticket says, and that belongs in the resilience budget.

Approve today and review the bill after 30 days.
