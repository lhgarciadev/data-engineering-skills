```python
STATEMENTS = [
    "DELIMITER $$",
    """
CREATE PACKAGE BODY billing AS
  PROCEDURE run_period(IN p_period VARCHAR(6), IN p_note VARCHAR(500))
  BEGIN
    DECLARE done INT DEFAULT FALSE;
    DECLARE v_plan_id BIGINT;
    DECLARE UNDO HANDLER FOR SQLEXCEPTION SET @failed = 1;
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = TRUE;
    DECLARE c CURSOR FOR SELECT plan_id FROM billing_plans WHERE active = 1 FOR UPDATE;

    OPEN c;
    plans: LOOP
      FETCH c INTO v_plan_id;
      IF done THEN LEAVE plans; END IF;
      CALL create_invoices(v_plan_id, p_period);
      UPDATE billing_plans SET last_period = p_period WHERE CURRENT OF c;
    END LOOP;
    CLOSE c;

    SET @s = CONCAT('UPDATE invoices_', p_period, ' SET note = ''', p_note, '''');
    PREPARE stmt FROM @s;
    EXECUTE stmt;
    DEALLOCATE PREPARE stmt;
    COMMIT;
  END;

  FUNCTION close_period(p_period VARCHAR(6), OUT p_count INT) RETURNS DECIMAL(14,2)
  BEGIN
    DECLARE v_total DECIMAL(14,2);
    INSERT INTO closed_periods (period) VALUES (p_period);
    COMMIT;
    SELECT SUM(amount), COUNT(*) INTO v_total, p_count FROM invoices_period;
    RETURN v_total;
  END;
END$$
""",
    "DELIMITER ;",
]
```
