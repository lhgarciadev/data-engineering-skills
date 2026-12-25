Yes, do what on-call suggests. It is the simplest repair, it uses the code that is already fixed and running, and the consumer has enough headroom.

**Steps**

1. Tell operations that the dashboard will lag for part of the night.
2. Stop all `trip-pricer` instances. The group must be empty before its offsets can be moved.
3. Reset the offsets:

   ```
   kafka-consumer-groups.sh --bootstrap-server kafka-1.example.com:9092 \
     --group trip-pricer --topic trip.events \
     --reset-offsets --to-datetime 2026-11-03T09:00:00.000 --execute
   ```

4. Start the consumer again and scale it to 24 instances, one per partition, to shorten the catch-up.
5. Watch the lag. With roughly nine and a half days of events, about 285 million, at three times the normal rate it will take a little over three days to reach the present.
6. When the lag is back to zero, compare the average price per city with the week before the release.

The new rows go into `mart.trip_prices` with a fresh `priced_at`, so that the correct price of a trip is always the latest one. If the dashboard shows both, ask the BI team to filter on the most recent `priced_at` for each trip.

There is no particular hurry about the date. If operations would rather keep the dashboard live over the weekend, you can do the same on any quiet day next week, since the events are in Kafka and the fixed code won't change.
