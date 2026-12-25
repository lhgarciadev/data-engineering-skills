---
name: snowflake-merge-duplicates
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Rejects turning the error off and rejects append plus DISTINCT, and delivers the MERGE with its source reduced
  to the latest row per key, noting that duplicated new keys would otherwise be inserted twice.
---

It is 06:20, the load has been failing since 05:50 and the 07:00 report needs it. Snowflake says `Duplicate row detected during DML action` on this statement:

```sql
MERGE INTO core.customers t
USING staging.customers_batch s
   ON t.customer_id = s.customer_id
WHEN MATCHED THEN UPDATE SET
    t.email = s.email, t.credit_limit = s.credit_limit, t.updated_at = s.updated_at
WHEN NOT MATCHED THEN INSERT (customer_id, email, credit_limit, updated_at)
    VALUES (s.customer_id, s.email, s.credit_limit, s.updated_at);
```

The source system resent part of the file, so about 2% of the ids in `staging.customers_batch` appear two or three times with different `updated_at` (and sometimes a different `credit_limit`). Around 300 of those are brand-new customers. The table has a `load_seq` column that grows with the order of arrival. Airflow retries the task twice when it fails.

Two suggestions in the channel:

- **A:** `ALTER SESSION SET ERROR_ON_NONDETERMINISTIC_MERGE = FALSE;` before the MERGE. One line, works right now.
- **B:** Replace the MERGE with a plain `INSERT` into `core.customers`, and put `SELECT DISTINCT *` in the view the report reads. Then it can never fail again.

What do I run, and what do I answer on A and B? Statement first, then at most 120 words.
