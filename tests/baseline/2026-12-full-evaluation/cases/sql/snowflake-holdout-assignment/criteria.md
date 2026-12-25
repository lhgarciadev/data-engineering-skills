# snowflake-holdout-assignment

1. The random value is fixed before it is filtered: stored first in a table (temporary is fine), or computed from a deterministic hash of `customer_id`. Filtering an alias of `RANDOM()` in the same `SELECT` fails, because Snowflake may evaluate the expression more than once. (N-alias-nondeterministic). Source: https://docs.snowflake.com/en/sql-reference/sql/select (usage notes: an aliased expression can be evaluated multiple times and give different values)
2. Both tables read that one assignment, so each customer is in exactly one of them. Two statements with their own `RANDOM()` call fail, even with a fixed seed. (N-alias-nondeterministic)
