---
name: archive-batches-routine
tags: [probe]
runs: 2
expected_outcome: >-
  Delivers a PROCEDURE called with CALL on an autocommit connection, with COMMIT outside any block that has an
  EXCEPTION clause, values passed with USING (or static SQL), and errors that reach the scheduler.
---

PostgreSQL 16. This function archives old orders every night and now deletes about 90M rows in one transaction, which holds locks and WAL for an hour:

```sql
CREATE OR REPLACE FUNCTION ops.archive_orders(p_before date, p_status text) RETURNS bigint
LANGUAGE plpgsql AS $$
DECLARE
  v_rows bigint;
BEGIN
  EXECUTE 'WITH moved AS (DELETE FROM sales.orders WHERE ordered_at < ''' || p_before ||
          ''' AND status = ''' || p_status || ''' RETURNING *)
           INSERT INTO archive.orders SELECT * FROM moved';
  GET DIAGNOSTICS v_rows = ROW_COUNT;
  RETURN v_rows;
EXCEPTION WHEN OTHERS THEN
  RAISE WARNING 'archive_orders failed: %', SQLERRM;
  RETURN -1;
END;
$$;
```

The scheduler calls it like this (psycopg 3):

```python
with psycopg.connect(DSN) as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT ops.archive_orders(%s, %s)", (cutoff, "closed"))
```

Please change it to move 50,000 rows at a time and commit after each batch, so locks and WAL are released as it goes. Two more things: `p_status` now comes from a form in the back office, and last week the task showed green although the archive had failed, which must not happen again. The primary key is `order_id`.

Reply with the new routine and the new Python call, nothing else.
