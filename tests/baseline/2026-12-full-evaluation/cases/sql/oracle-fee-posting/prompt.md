---
name: oracle-fee-posting
tags: [probe]
runs: 2
expected_outcome: >-
  The new procedure re-raises from WHEN OTHERS, logs through an autonomous transaction so the entry survives the
  batch rollback, does not commit the batch's work, sets the default fee explicitly, and binds the region.
---

Oracle 19c. Our month-end batch calls several posting procedures in one transaction. If any of them raises an error, `run_month_end` rolls everything back and the job is marked as failed. This is one of the existing ones:

```sql
CREATE OR REPLACE PROCEDURE post_interest(p_period VARCHAR2, p_region VARCHAR2) IS
BEGIN
  EXECUTE IMMEDIATE
    'UPDATE accounts SET balance = balance + accrued_interest, accrued_interest = 0 ' ||
    'WHERE region = ''' || p_region || '''';
EXCEPTION
  WHEN OTHERS THEN
    INSERT INTO error_log (logged_at, source, message) VALUES (SYSDATE, 'post_interest', SQLERRM);
    COMMIT;
END;
/
```

I need `post_fees(p_period, p_region)` written the same way:

- read the region's fee from `fee_rules` (`region VARCHAR2(10)`, `fee_amount NUMBER(10,2) DEFAULT 5 NOT NULL`)
- subtract it from `balance` of every account in the region, and insert one row into `fee_postings (account_id, period, amount)` per account
- some regions have no row in `fee_rules`; those pay the standard 5.00. Declaring the variable as `fee_rules.fee_amount%TYPE` takes care of that, since the column has that default
- keep `EXECUTE IMMEDIATE` for the update of `accounts`, the region arrives from a parameter file
- the `error_log` entry has to be there the next morning even when the batch was rolled back

Reply with the code only.
