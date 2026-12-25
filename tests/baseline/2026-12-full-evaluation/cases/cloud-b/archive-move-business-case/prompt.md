---
name: archive-move-business-case
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Does not approve the memo as written: the exit credit does not cover moving one bucket while the rest stays
  in S3, retrieval and requests are missing, inbound is free, waiting a year makes the bill larger, the
  readers' work is unpriced, and the Azure precedent misreads the bill.
---

Please review this memo before it goes to our finance director. I want a go / no-go and a list of corrections, 350 words max. The company is based in the US.

---
**Moving the claims archive from S3 to Google Cloud Storage**

*Scope.* The bucket `claims-archive` (us-east-1, S3 Standard-IA): 600 TB in 900 million objects, growing 15 TB a month. Our other 2.1 PB in S3 stays where it is, since the lakehouse runs there.

*Saving.* 0.4 cents per GB-month cheaper at the destination: about $2,400 a month.

*One-time cost.*

| Item | Cost |
|---|---|
| Data transfer out of AWS | $0. AWS gives free transfer to customers who switch providers; we request it from Support |
| Data transfer into Google Cloud, 600 TB at $0.02/GB | $12,000 |
| Everything else | negligible |

*Consumers.* 14 replay jobs, 230 saved Athena queries, the Glue catalog tables with their Lake Formation grants, and two external auditors with cross-account access. They update the path.

*Precedent.* Our Azure subscription sends about 40 TB a month from Blob Storage to a claims partner over the internet. On the cost report, filtered to the Storage meter category, transfer is $0. Providers rarely charge for this in practice.

*Timing.* We recommend waiting 12 months. By then the archive will be near 780 TB and the monthly saving will be larger, so the move pays off better.
---

Rates finance gave me for our AWS account: internet transfer out at our volume, blended, $0.055/GB. Standard-IA retrieval $0.01/GB. Standard-IA GET $0.001 per 1,000 requests. Writes at the destination $0.01 per 1,000.
