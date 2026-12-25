---
name: webhook-dedupe-review
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Picks dropDuplicatesWithinWatermark on event_id with a delay of at least 72 hours (or a keyed MERGE), because dropDuplicates keyed on the id alone never evicts and the redelivery carries a new time. Keeps the step, and says what it costs in state.
---

Our payment provider sends webhooks, we put them on Kafka and this Spark 3.5 job writes them to a Delta table that the payouts report sums:

```python
events = (
    read_topic("provider.webhooks", "event_id string, type string, amount_minor long, delivered_at timestamp")
    .withWatermark("delivered_at", "10 minutes")
    .dropDuplicates(["event_id"])
)
(events.writeStream.format("delta").outputMode("append")
    .option("checkpointLocation", CHECKPOINTS + "/webhooks")
    .toTable("silver.provider_events"))
```

Facts:
- 20 million events a day, running for 45 days. The state store has 900 million rows and the micro-batches went from 20 seconds to 4 minutes.
- The provider retries an event until we answer 200, for up to 72 hours. Each attempt has the same `event_id` and a new `delivered_at`.
- Yesterday 0.3% of the events were repeats, nearly all of them within an hour.

Three pull requests are open to fix the slowdown:

- PR 1 changes the keys to `["event_id", "delivered_at"]`.
- PR 2 keeps the line as it is and raises the watermark from 10 minutes to 72 hours.
- PR 3 removes the step: "0.3% is noise, and the provider hardly ever repeats".

Which one do I merge? If none, write the lines that should go in instead. Give the reason for each verdict in a sentence or two and what your choice will cost us in state.
