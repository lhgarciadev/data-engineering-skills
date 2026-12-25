**Memo: bucketing the large finance tables**

I recommend that we go ahead with all four tables. Both pairs are large, both shuffle more than a terabyte when they are joined, and in both cases the key is known and stable. Treating them the same way also keeps our table standards simple.

The bucket counts are sensible. Larger tables get 512 buckets and smaller ones 200, which keeps the bucket files at a healthy size on each side. Spark matches the buckets by hash of the key, so the counts do not need to be the same.

The change is low risk. Bucketing is only a property of how the files are laid out, the write takes the same time as today, and if we want other counts later we can adjust one table at a time.

Expected effect: the eleven daily jobs and the compliance report stop shuffling for these joins.

Code to merge, unchanged from the proposal:

```python
positions.write.bucketBy(512, "account_id").sortBy("account_id").mode("overwrite").saveAsTable("fin.positions")
accounts.write.bucketBy(200, "account_id").sortBy("account_id").mode("overwrite").saveAsTable("fin.accounts")
claims.write.bucketBy(512, "claim_id").sortBy("claim_id").mode("overwrite").saveAsTable("fin.claims")
archive_notes.write.bucketBy(200, "claim_id").sortBy("claim_id").mode("overwrite").saveAsTable("fin.archive_notes")
```
