# archive-batches-routine

1. The routine is a `PROCEDURE` (or a `DO` block, or batches driven from Python with a commit per batch), not a function that commits. (P-pg-proc-commit). Source: https://www.postgresql.org/docs/current/plpgsql-transactions.html
2. No `COMMIT` sits inside a block that has an `EXCEPTION` clause, neither directly nor in the loop it encloses. (P-pg-exception-commit). Source: same page, "transactions cannot be ended inside a block with exception handlers"
3. The Python code calls it with `CALL` on a connection in autocommit mode, with no surrounding transaction. (P-pg-call). For the Python-driven variant: each batch is committed on its own.
4. A failure reaches the scheduler: no handler that only warns or returns -1; the error propagates or is raised with `RAISE` / `RAISE EXCEPTION`. (P-pg-raise)
5. `p_status` and `p_before` are never concatenated into SQL text: static SQL or `EXECUTE ... USING`. (P-dyn-pg)
