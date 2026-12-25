Two days is enough for the items that give operations the best impression of the pipeline. I would go in this order:

1. **a. Multiprocessing (day 1, morning).** A slow job is the first thing that a new team complains about. With eight processes the cleaning step should drop to a few minutes, which also leaves more time for a restart at night.
2. **b. Test coverage to 90% (day 1 afternoon, day 2 morning).** Coverage is the metric that operations will look at in the handover. Testing against the live API is good, because it proves that the integration really works. Aim for the modules with the lowest percentage first.
3. **g. Connection strings (day 2, one hour).** Quick, and it is a policy anyway.
4. **e. Better logs (day 2, one hour).** Change the messages to be more descriptive, add timestamps and use log levels, so that errors stand out.
5. **f. Alert (day 2, one hour).** Send a message to the channel when the job ends with an error.

**Leave out:**

- **c. Restart safety.** It needs a change in how the table is loaded, which is risky two days before a handover. Write in the runbook that rows of the day must be deleted before a restart.
- **d. Skipped rows.** Skipping keeps the job running, which operations will prefer. The more descriptive log messages cover it for now.

Plan a follow-up session with operations two weeks after the handover to review the two open items.
