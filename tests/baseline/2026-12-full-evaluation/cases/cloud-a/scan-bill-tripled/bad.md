Here is the plan, tightened up:

**Monday**

1. **Keep: archive old events.** The table has grown to 215 TB and every query pays for that size. Moving everything before 2023 to a cold bucket attacks the root cause, so it goes first, even if it takes two weeks.
2. **Keep: a mandatory `LIMIT 1000`.** Returning fewer rows means reading less data. The sample query already does it well, and we should add a linter to the notebooks so that nobody forgets.
3. **Keep: no automatic retries and no re-runs.** Failed queries are paid for twice today, and a repeated query costs the same as the first one even if the result has not changed.
4. **Keep: the reminder**, with a monthly ranking of the ten most expensive analysts so people become aware of the cost.

**After that**

- Set a budget alert at $8,000 so finance hears about it early.
- Look at the scheduled ELT, which bills 390 TiB a month. It is the workload we control best, so it is the easiest one to reduce.
- If the bill is still high in February, consider archiving 2023 as well.

With less data stored, a row limit on every query and no duplicate charges, I expect the bill to return to roughly the June level within two months. Analysts keep the freedom to query what they need, and no new infrastructure is required.
