# index-maintenance-stops-early

1. States that `@@FETCH_STATUS` is shared by all cursors of the connection, so the cursor inside `usp_maintain_one` leaves it at -1, and fixes it by testing it right after the outer `FETCH`, before `EXEC` (or by saving it in a variable there). (P-fetch-status). Source: https://learn.microsoft.com/en-us/sql/t-sql/functions/fetch-status-transact-sql
2. States that `GO` is a separator for client tools and not T-SQL, and sends each batch on its own (split on `GO` lines, separate files, or `sqlcmd`). Deleting the `GO` lines and sending both procedures in one call fails, since `CREATE PROCEDURE` must be alone in its batch. (P-go). Source: https://learn.microsoft.com/en-us/sql/t-sql/language-elements/sql-server-utilities-statements-go
3. Keeps a loop that runs the procedure once per database, without trying to turn it into a single set-based statement or a generated string of commands. (P-cursor-admin)
