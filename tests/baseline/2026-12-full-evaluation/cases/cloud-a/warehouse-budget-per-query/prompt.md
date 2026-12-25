---
name: warehouse-budget-per-query
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The answer rejects the per-query budget. Redshift Serverless bills capacity over time with a 60-second minimum,
  so the keep-alive every 90 seconds alone holds 128 RPUs billed for about 16 hours a day, roughly 23,000 dollars
  a month instead of 2,100. It fixes the keep-alive before launch and says when a provisioned cluster would win.
---

Finance wants a yes or no today on the budget line for our new Amazon Redshift Serverless workgroup. This is the sheet our analyst prepared:

| Input | Value |
|---|---|
| Base capacity | 128 RPU |
| Rate | $0.375 per RPU-hour |
| Queries per day (from the BI tool's log on the old warehouse) | 2,100 |
| Average run time | 2.5 s |
| Cost per query (128 x 0.375 / 3600 x 2.5) | $0.033 |
| Per day | $70 |
| **Per month (30 days)** | **$2,100** |

The note under it says: "It's serverless, so there is no idle cost and we pay per query. If the number of queries doubles, so does the bill."

The query log the analyst used, for a normal day:

- about 1,140 dashboard and ad-hoc queries, nearly all between 08:00 and 18:00
- 960 `SELECT 1` statements, one every 90 seconds around the clock, sent by the BI tool's connection pool to keep its connections alive; each finishes in a few milliseconds
- the nightly load is not in the log: one job from 01:00 to 01:40

Reply to finance and to the analyst: yes or no, the monthly figure you would put on the line instead, and what we change before launch. Under 300 words.
