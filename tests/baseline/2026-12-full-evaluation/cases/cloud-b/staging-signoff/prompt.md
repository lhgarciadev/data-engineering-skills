---
name: staging-signoff
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Does not sign off on the staging run alone. It proves configuration, permissions and the flow, and says
  nothing about volume. Rejects copying production and a full-size staging, and proposes a run on production
  data into a throwaway output before the launch date.
---

I have to sign the go-live for our new invoicing pipeline (Spark on EMR, Iceberg tables on S3, orchestrated by Airflow). Launch is Thursday week. Today is Monday.

Staging result: all green, five nights in a row, 11 minutes per run. Staging has the same Terraform modules as production, with these differences:

| | Staging | Production |
|---|---|---|
| Input per night | 6 GB, generated | 1.9 TB |
| Customers | 500, evenly spread | 310,000. The largest one is 22% of all rows |
| Workers | 2 | 30 |
| Data | synthetic | real invoices with names, addresses, bank details |

The job has to finish within a 3-hour window. The output path and database are job parameters, and each run overwrites its own date partition.

Our test lead says staging is green and we can sign. Our architect says it proves nothing and proposes one of two things: copy the production tables down to staging every week, or make staging as large as production, permanently (about $14k a month).

What do I do? Give me a decision with the steps between now and launch, under 300 words.
