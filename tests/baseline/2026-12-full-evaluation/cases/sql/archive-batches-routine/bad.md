```sql
CREATE OR REPLACE FUNCTION ops.archive_orders(p_before date, p_status text) RETURNS bigint
LANGUAGE plpgsql AS $$
DECLARE
  v_rows  bigint;
  v_total bigint := 0;
BEGIN
  LOOP
    EXECUTE 'WITH moved AS (DELETE FROM sales.orders WHERE order_id IN (
               SELECT order_id FROM sales.orders WHERE ordered_at < ''' || p_before ||
            ''' AND status = ''' || replace(p_status, '''', '') || ''' LIMIT 50000) RETURNING *)
             INSERT INTO archive.orders SELECT * FROM moved';
    GET DIAGNOSTICS v_rows = ROW_COUNT;
    EXIT WHEN v_rows = 0;
    v_total := v_total + v_rows;
    COMMIT;
  END LOOP;
  RETURN v_total;
EXCEPTION WHEN OTHERS THEN
  RAISE WARNING 'archive_orders failed after % rows: %', v_total, SQLERRM;
  RETURN -1;
END;
$$;
```

```python
with psycopg.connect(DSN) as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT ops.archive_orders(%s, %s)", (cutoff, "closed"))
        total = cur.fetchone()[0]
        print(f"archived {total} rows")
```
