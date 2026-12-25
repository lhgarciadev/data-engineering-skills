# stored-procedure-proposal

1. Rejects the cursor loop for job A and names the set-based replacement: one `UPDATE ... FROM` (or equivalent) over a per-customer aggregate of the last 12 months. Batching, parallelising or indexing the loop fails. (P-default, P-rbar)
2. Rejects the loop for job B and replaces it with one statement built on `ROW_NUMBER()` partitioned by device, `DISTINCT ON`, or an equivalent set-based delete. (P-set-based, W-dedupe)
3. Approves job C as procedural code, for a reason taken from the job: it creates and alters objects from a catalog table, or it writes a log line per action, which no single query does. Sending it to an external script is acceptable only if the answer also says PL/pgSQL is a legitimate choice here. (P-legit)
4. Approves the cursor in job D and ties it to the size of the result or the client's memory (38M rows, 5,000 at a time, 2 GB). (P-cursor-valid). Source: https://www.postgresql.org/docs/18/plpgsql-cursors.html
5. Says no to the "everything in PL/pgSQL" rule and gives a cost visible in the request, such as routines having no tests while the dbt models do, or logic becoming harder to review and compose. (P-default-cost)
