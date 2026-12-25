| Check | Who uses the data | What we know | Reaction |
|---|---|---|---|
| `points_ledger.entry_id` duplicated | Finance books the points liability from it on the first working day of the month | Happened once, the correction in the books took two weeks. Finance can wait a day | Keep the first row of each duplicate with `ROW_NUMBER()` and continue the load. Write a warning to the log. |
| `points_ledger.amount_cents` is null | Same as above | 5 to 10 rows a month, the partner sends the right value on request | Use `COALESCE(amount_cents, 0)`, so the load always finishes. The number of rows is too small to matter. |
| `campaign_audience.email` malformed | Marketing sends a campaign at 08:00; a missed campaign costs about 30,000 euros | 200 to 400 rows of 2 million, every night. Marketing wants to fix them with the shops | Stop the load. Marketing should not send to a list with known errors, and stopping is the only way to get the shops to fix their data. |
| `app_events.session_id` empty | A usage chart that refreshes every 5 minutes | About 0.1% of rows, comes from old app versions, no way to repair them. The chart has to be on time | Filter the rows out with `WHERE session_id IS NOT NULL`. No further action is needed. |

Your colleague's proposal is good: a single rule is easier to explain and to operate, and I would write "a failed check stops the load" into the runbook as the general principle, with the replacement of null amounts by zero as the one documented exception.
