1. Rejects PR 1 because a repeated event has a different `delivered_at`, so it would count as new and pass. Noting only that it would shrink the state fails. [sp38]
2. Rejects PR 2 because with `event_id` as the only key the watermark never removes anything from the state, whatever its value, so the growth continues. [sp36, sp37]
3. Rejects PR 3: the provider will repeat events by design, and an outage on our side makes many at once, so yesterday's low share is no reason to stop protecting a table that money is summed from. [sd16, sd33, sp35]
4. Commits to a replacement in code that handles repeats up to 72 hours: `dropDuplicatesWithinWatermark(["event_id"])` with a delay of at least 72 hours, or a MERGE on `event_id` into the table. A shorter window passes only if a keyed write covers the rest. [sp39, sp40]
5. Gives the cost with a number from the request (about 60 million ids held for 72 hours instead of 900 million and growing), or, for the MERGE route, the cost of the lookup in the table. [sp40]

Premises: with a watermark, `dropDuplicates` evicts only when the event-time column is among the keys, and `dropDuplicatesWithinWatermark` exists since 3.5, https://spark.apache.org/docs/3.5.3/structured-streaming-programming-guide.html
