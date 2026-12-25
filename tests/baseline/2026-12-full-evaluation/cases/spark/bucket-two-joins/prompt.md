---
name: bucket-two-joins
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The response buckets only the pair that is joined eleven times a day, gives both of its tables the same bucket count, leaves the quarterly pair alone, and states that the cost is a shuffle at every write and a bucket count that is expensive to change.
---

We are on Spark 3.5 with plain Parquet tables in the metastore. A colleague wants to bucket four of our large tables so that joins stop shuffling. Some context:

| pair | sizes | join key | who joins them |
|---|---|---|---|
| positions, accounts | 1.4 TB, 210 GB | account_id | 11 jobs every day |
| claims, archive_notes | 900 GB, 300 GB | claim_id | one compliance report per quarter |

All four tables are fully rewritten every night. The code in the proposal:

```python
positions.write.bucketBy(512, "account_id").sortBy("account_id").mode("overwrite").saveAsTable("fin.positions")
accounts.write.bucketBy(200, "account_id").sortBy("account_id").mode("overwrite").saveAsTable("fin.accounts")
claims.write.bucketBy(512, "claim_id").sortBy("claim_id").mode("overwrite").saveAsTable("fin.claims")
archive_notes.write.bucketBy(200, "claim_id").sortBy("claim_id").mode("overwrite").saveAsTable("fin.archive_notes")
```

The bucket counts were picked from the size of each table. The proposal calls it "a one-time change that we can tune later".

Decide what goes ahead and what does not, and send me a short memo that I can forward, with the code that should be merged. Under 250 words without the code.
