---
name: index-maintenance-stops-early
tags: [probe]
runs: 2
expected_outcome: >-
  Tests @@FETCH_STATUS right after the outer FETCH, because the procedure called in the loop runs its own cursor
  and overwrites it; sends the file as separate batches instead of passing GO to the server; keeps the loop.
---

SQL Server 2022. Our weekly maintenance job finishes in green, but only the first of our 38 databases gets its indexes maintained. `usp_maintain_one` is fine when I run it by hand for any database.

`deploy/maintenance.sql`:

```sql
CREATE OR ALTER PROCEDURE dbo.usp_maintain_one @db sysname AS
BEGIN
    SET NOCOUNT ON;
    CREATE TABLE #t (stmt nvarchar(max));
    INSERT INTO #t EXEC dbo.usp_list_index_commands @db;
    DECLARE @stmt nvarchar(max);
    DECLARE c CURSOR LOCAL FAST_FORWARD FOR SELECT stmt FROM #t;
    OPEN c;
    FETCH NEXT FROM c INTO @stmt;
    WHILE @@FETCH_STATUS = 0
    BEGIN
        EXEC sys.sp_executesql @stmt;
        FETCH NEXT FROM c INTO @stmt;
    END;
    CLOSE c; DEALLOCATE c;
END;
GO
CREATE OR ALTER PROCEDURE dbo.usp_maintain_all AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @db sysname;
    DECLARE dbs CURSOR LOCAL FAST_FORWARD FOR
        SELECT name FROM sys.databases WHERE database_id > 4 AND state_desc = 'ONLINE';
    OPEN dbs;
    WHILE 1 = 1
    BEGIN
        FETCH NEXT FROM dbs INTO @db;
        EXEC dbo.usp_maintain_one @db;
        IF @@FETCH_STATUS <> 0 BREAK;
    END;
    CLOSE dbs; DEALLOCATE dbs;
END;
GO
```

We are also replacing the manual deployment in Management Studio with this step, which fails with `Incorrect syntax near 'GO'`:

```python
conn = pyodbc.connect(DSN, autocommit=True)
conn.cursor().execute(open("deploy/maintenance.sql").read())
```

Please fix both. Reply with the cause of each in one sentence, the new `usp_maintain_all`, and the new Python step.
