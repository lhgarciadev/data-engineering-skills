---
name: tsql-standard-review
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Amends or rejects each rule: temp tables for large sets, re-raise with THROW so the Agent job fails, explicit
  transactions with one outermost rollback, sp_executesql with parameters, and cursors banned for row processing
  but allowed for per-database administration.
---

I own the T-SQL standard for our team (SQL Server 2019, 14 developers, about 200 procedures run by SQL Server Agent; on-call gets paged when a job fails). A senior developer sent these five rules for approval:

> 1. **Table variables only, no `#temp` tables.** They take fewer locks and write less log. Applies to all procedures, from the 40-row lookup lists to the 6-million-row staging sets that we join to `sales`.
> 2. **Every procedure ends with the same CATCH:** `INSERT INTO dbo.error_log (msg) VALUES (ERROR_MESSAGE());` and nothing else, so one bad procedure does not stop the job. New code that needs to raise its own errors uses `RAISERROR`.
> 3. **Put related updates inside `TRY`,** which makes them all-or-nothing. A nested procedure opens its own `BEGIN TRANSACTION`, so its `ROLLBACK` undoes only its own part.
> 4. **Dynamic SQL:** build the string and double the single quotes in every value with `REPLACE(@x, '''', '''''')`.
> 5. **No cursors, ever.** This includes the weekly job that runs `DBCC CHECKDB` and index maintenance for each of our 60 databases.

For each rule: approve, amend or reject, with the replacement text I should publish and one sentence with the reason. Table or list, under 400 words.
