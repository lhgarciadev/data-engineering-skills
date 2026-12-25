---
name: customer-upsert-both-clusters
tags: [probe]
runs: 2
expected_outcome: >-
  Replaces MERGE ... RETURNING with INSERT ... ON CONFLICT, which runs on PostgreSQL 14 and 16, reduces the
  staging table to the latest row per customer, and still returns inserted and updated counts.
---

I wrote this on my laptop (PostgreSQL 17) and it works there. It has to be a single file that runs unchanged on both of our production clusters: the EU one is on PostgreSQL 16 and the US one is still on 14 until the second quarter.

```sql
WITH m AS (
    MERGE INTO crm.customers AS t
    USING staging.customers AS s
       ON t.customer_id = s.customer_id
    WHEN MATCHED THEN UPDATE SET
        email = s.email, city = s.city, updated_at = s.updated_at
    WHEN NOT MATCHED THEN INSERT (customer_id, email, city, updated_at)
        VALUES (s.customer_id, s.email, s.city, s.updated_at)
    RETURNING merge_action() AS action
)
SELECT count(*) FILTER (WHERE action = 'INSERT') AS inserted,
       count(*) FILTER (WHERE action = 'UPDATE') AS updated
FROM m;
```

```sql
CREATE TABLE crm.customers (
    customer_id bigint PRIMARY KEY, email text, city text, updated_at timestamptz NOT NULL
);
CREATE TABLE staging.customers (
    customer_id bigint NOT NULL, email text, city text, updated_at timestamptz NOT NULL, file_line bigint
);
```

`staging.customers` holds everything received during the day, so a customer who edited their profile twice is in there twice. The scheduler reads the two counts from the result and stores them.

Reply with the file only.
