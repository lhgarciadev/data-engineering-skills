---
name: analyst-storage-grant
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Declines the bucket-level read. It would hand over full files outside Lake Formation's column and row rules
  and its audit, neither encryption nor the private endpoint limits an authorised reader, and it would tie
  notebooks to an internal file layout. Offers a governed route to the same need.
---

Access request DR-1182, waiting for my approval as data platform owner:

> **Who:** 14 marketing analysts (role `mkt-analyst`)
> **What:** `s3:GetObject` and `s3:ListBucket` on `s3://lake-prod/curated/customers/*`
> **Why:** they use DuckDB in notebooks. Through Athena a campaign pull takes 90 seconds, reading the Parquet files directly takes 8.
> **Risk assessment (filled in by the requester's lead):** Low. Read-only, nobody can break anything. The bucket is encrypted at rest with AES-256. The bucket can only be reached through our VPC endpoint. They already have access to `customers` in Athena, so this is the same data by another route.

For context: in Athena, `mkt-analyst` reads the table `curated.customers` with Lake Formation. They don't get `national_id`, `phone` and `income_band`, and they only see rows with `marketing_consent = true` (about 5.1 of 8.4 million customers). The files hold all columns and rows. We rewrite that table's layout two or three times a year (partitions, file names, column order).

They need the first campaign list by Thursday. What do I answer? Write the reply to the ticket, 250 words max.
