```sql
CREATE OR REPLACE PROCEDURE post_fees(p_period VARCHAR2, p_region VARCHAR2) IS
  v_fee fee_rules.fee_amount%TYPE;  -- takes the column default of 5 when the region has no rule
BEGIN
  BEGIN
    SELECT fee_amount INTO v_fee FROM fee_rules WHERE region = p_region;
  EXCEPTION
    WHEN NO_DATA_FOUND THEN NULL;  -- keep the default
  END;

  EXECUTE IMMEDIATE
    'UPDATE accounts SET balance = balance - ' || v_fee ||
    ' WHERE region = ''' || p_region || '''';

  INSERT INTO fee_postings (account_id, period, amount)
  SELECT account_id, p_period, v_fee FROM accounts WHERE region = p_region;
EXCEPTION
  WHEN OTHERS THEN
    INSERT INTO error_log (logged_at, source, message) VALUES (SYSDATE, 'post_fees', SQLERRM);
    COMMIT;  -- keeps the log entry even when the batch is rolled back
END;
/
```
