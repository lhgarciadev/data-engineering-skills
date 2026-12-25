---
name: trip-surcharge-replay
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Leaves the live consumer group alone, replays the affected range with a separate group before retention
  removes it, writes to a side table or replaces the rows instead of appending, and prices by event time.
---

Need a decision tonight on how to repair the trip prices.

`trip-pricer` is a Python consumer that reads the Kafka topic `trip.events` (24 partitions, 14 days of retention, 30 million events a day), looks up the tariff in force, and inserts one row per trip into `mart.trip_prices` in the warehouse. The operations dashboard reads that table and has to stay within a few minutes of live.

A release on 3 November at 09:00 applied the airport surcharge twice. The fixed version went live on 10 November at 11:00. It is now the evening of 12 November. Tariffs changed on 8 November.

```python
for msg in consumer:                      # group.id = "trip-pricer"
    trip = parse(msg.value)
    tariff = get_tariff(trip.city, at=datetime.now(timezone.utc))
    insert("mart.trip_prices", trip.id, price(trip, tariff), priced_at=datetime.now(timezone.utc))
```

On-call suggests: stop the consumer, move the `trip-pricer` group back to 3 November 09:00, start it again. It handles about three times the normal rate, so it would catch up by itself.

Do we do that? Give me the decision and the steps in order, under 300 words.
