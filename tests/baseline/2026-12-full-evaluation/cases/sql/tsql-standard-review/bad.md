| Rule | Decision | Text to publish |
|---|---|---|
| 1. Table variables only | **Approve** | "Use table variables in all procedures." They live in memory and avoid locking, so the benefit grows with the size of the set; the 6-million-row staging sets gain the most |
| 2. Common CATCH | **Approve** | "Every procedure ends with a CATCH that writes to `dbo.error_log`." On-call can review the table in the morning, which is better than a page at night for a single failed procedure. `RAISERROR` stays the way to raise custom errors, since everybody knows it |
| 3. TRY for related updates | **Approve** | "Group related updates in one TRY block." If the second update fails, control passes to CATCH and the first one is undone. Nested transactions keep each procedure independent |
| 4. Dynamic SQL | **Approve with an addition** | "Double the quotes in every value and reject strings longer than 100 characters." That closes the injection risk without changing existing code |
| 5. No cursors | **Approve** | "Cursors are not allowed." The weekly job should move to a single set-based statement as well; until then, an exception is not justified, because exceptions tend to spread |

I would publish it on Monday and give the team one quarter to bring the 200 procedures in line. Add a check to the pull request template so reviewers confirm the five rules.
