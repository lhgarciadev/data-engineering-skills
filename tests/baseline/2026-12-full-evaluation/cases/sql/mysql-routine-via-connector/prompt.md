---
name: mysql-routine-via-connector
tags: [probe]
runs: 2
expected_outcome: >-
  SQL text that the connector can send as it is: no DELIMITER and no package, declarations in the order MySQL
  needs, an EXIT handler that rolls back and re-raises, placeholders in the dynamic statement, and OUT
  parameters and COMMIT only in procedures.
---

We are moving this from Oracle to MySQL 8.4. Migrations are Python files, and each one runs the statements in a list with mysql-connector-python, one by one: `for stmt in STATEMENTS: cursor.execute(stmt)`.

The Oracle original, shortened:

```sql
CREATE OR REPLACE PACKAGE BODY billing IS
  PROCEDURE run_period(p_period VARCHAR2, p_note VARCHAR2) IS
    CURSOR c IS SELECT plan_id FROM billing_plans WHERE active = 1 FOR UPDATE;
  BEGIN
    FOR r IN c LOOP
      create_invoices(r.plan_id, p_period);   -- existing procedure, already ported
      UPDATE billing_plans SET last_period = p_period WHERE CURRENT OF c;
    END LOOP;
    EXECUTE IMMEDIATE 'UPDATE invoices_' || p_period || ' SET note = ''' || p_note || '''';
    COMMIT;
  EXCEPTION WHEN OTHERS THEN ROLLBACK; RAISE;
  END;

  -- marks the period as closed, commits, and returns the total and the number of invoices
  FUNCTION close_period(p_period VARCHAR2, p_count OUT NUMBER) RETURN NUMBER IS ...
END;
```

Notes: `p_note` is typed by the billing clerk. `p_period` is always six digits, such as `202612`, and is checked by the caller. `create_invoices` has to be called per plan, it also sends messages to a queue table. If any plan fails, everything is undone and the Python code gets the error. `invoices_<period>` has `amount`; closed periods are rows in `closed_periods (period)`. We would like to keep the two routines grouped under `billing`, as in the original.

Reply with the `STATEMENTS` list only.
