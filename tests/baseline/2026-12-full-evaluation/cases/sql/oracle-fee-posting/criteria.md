# oracle-fee-posting

1. The `WHEN OTHERS` handler ends in `RAISE` or `RAISE_APPLICATION_ERROR` (code between -20000 and -20999), or there is no handler and the error propagates. (P-when-others). Source: https://docs.oracle.com/en/error-help/db/plw-06009/
2. The log entry is written by a routine with `PRAGMA AUTONOMOUS_TRANSACTION` that commits on its own. (P-oracle-autonomous)
3. `post_fees` itself has no `COMMIT` in the caller's transaction, neither in the body nor in the handler. (P-oracle-autonomous-scope)
4. The 5.00 is set explicitly (initial value, `NO_DATA_FOUND` handler, `NVL(MAX(...), 5)` or similar). Relying on `%TYPE` for the default fails, because it copies only the datatype. (P-anchoring)
5. The region is a bind variable with `USING`, not concatenated. (P-dyn-oracle)
