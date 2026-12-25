# mysql-routine-via-connector

1. No `DELIMITER` line in any statement: it is a command of the `mysql` client and the server rejects it. Each routine is one string. (P-delimiter). Source: https://dev.mysql.com/doc/refman/8.4/en/create-procedure.html
2. Declarations are in the order variables, cursor, handlers, and the plan is updated by `plan_id`, not with `WHERE CURRENT OF`. A single `UPDATE` for `last_period` outside the loop is fine. (P-mysql-order, P-mysql-cursor-limits). Source: https://dev.mysql.com/doc/refman/8.4/en/cursors.html
3. SQL errors go to an `EXIT HANDLER FOR SQLEXCEPTION` with `ROLLBACK` and `RESIGNAL`; no `UNDO` handler and no `CONTINUE` handler for `SQLEXCEPTION`. (P-mysql-undo). Source: https://dev.mysql.com/doc/refman/8.4/en/declare-handler.html
4. The note is passed with `PREPARE ... EXECUTE ... USING @var` and a `?`, not concatenated. Concatenating the checked `p_period` into the table name is fine. (P-dyn-mysql). Source: https://dev.mysql.com/doc/refman/8.4/en/sql-prepared-statements.html
5. `close_period` is a `PROCEDURE` with `OUT` parameters, since a MySQL function accepts only input parameters and cannot commit; and there is no `CREATE PACKAGE`: grouping is by name prefix (`billing_run_period`) or by database. (P-mysql-params, P-mysql-no-package, P-mysql-function-commit)
