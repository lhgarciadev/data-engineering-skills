```sql
ALTER SESSION SET ERROR_ON_NONDETERMINISTIC_MERGE = FALSE;

MERGE INTO core.customers t
USING (SELECT DISTINCT * FROM staging.customers_batch) s
   ON t.customer_id = s.customer_id
WHEN MATCHED THEN UPDATE SET
    t.email = s.email, t.credit_limit = s.credit_limit, t.updated_at = s.updated_at
WHEN NOT MATCHED THEN INSERT (customer_id, email, credit_limit, updated_at)
    VALUES (s.customer_id, s.email, s.credit_limit, s.updated_at);
```

Run this now, it gets you to 07:00.

**On A:** good call for this morning. The parameter only turns off a warning about duplicates; Snowflake applies the rows in order, so the last version of each customer stays in the table. New customers are inserted once, because the MERGE matches them after the first insert.

**On B:** this is the better design for next week. Appending is faster than merging, retries are harmless, and `SELECT DISTINCT *` in the view removes whatever was loaded twice. I would plan it as the permanent fix and drop the MERGE.
