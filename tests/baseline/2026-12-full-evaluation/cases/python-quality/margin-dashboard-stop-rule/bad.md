**Decision: approved for both consumers**

We add a circuit breaker to the `margin_daily` DAG. After the nightly build, the existing check compares the row count and the total with the ledger. If one of them fails, the breaker opens and the DAG stops at once.

**Effect for the consumers**

- **Management dashboard:** it continues to show the last good data until the next successful run. For trends this is sufficient.
- **Bank file:** the export also uses the last good data, so the bank receives its file on time at 09:00 and no process on their side is disturbed.

This is the usual meaning of a circuit breaker: as in software architecture, the consumer is served from the last known state while the broken part recovers.

**Implementation**

1. Turn the check task into a `ShortCircuitOperator` that skips everything after it.
2. Set the retries of the build to three, so that temporary problems repair themselves.
3. Close the breaker automatically with the next successful night.

**Effort:** half a day. No change to the table, the dashboard or the export is needed.

**Risk:** low. In the worst case, the numbers are one day old, and that is not worth a message to the users, as it would only cause questions.

We should review the thresholds of the check after a month, because a check that is too strict would stop the DAG too often.
