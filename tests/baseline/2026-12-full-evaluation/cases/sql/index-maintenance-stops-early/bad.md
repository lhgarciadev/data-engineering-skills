**Cause 1:** `FAST_FORWARD` cursors read ahead, so the outer cursor loses its position when another procedure runs in between.

**Cause 2:** pyodbc runs with an old compatibility level that does not know `GO`.

```sql
CREATE OR ALTER PROCEDURE dbo.usp_maintain_all AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @sql nvarchar(max);
    -- no cursor needed: build one command for all databases
    SELECT @sql = STRING_AGG(CAST('EXEC dbo.usp_maintain_one ''' + name + ''';' AS nvarchar(max)), ' ')
    FROM sys.databases
    WHERE database_id > 4 AND state_desc = 'ONLINE';
    EXEC sys.sp_executesql @sql;
END;
```

```python
sql = open("deploy/maintenance.sql").read().replace("GO", "")
conn = pyodbc.connect(DSN, autocommit=True)
conn.cursor().execute(sql)
```

Replacing the cursor also makes the job faster, because everything runs in a single statement. Redeploy, run the job once by hand and check that all 38 databases appear in the log.
