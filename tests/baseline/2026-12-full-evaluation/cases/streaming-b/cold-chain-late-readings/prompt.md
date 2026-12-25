---
name: cold-chain-late-readings
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Keeps the short watermark for dispatch, adds 48 h of allowed lateness (the state is tiny), overwrites by truck and hour because the window fires again, and sends anything later to an inspectable output.
---

Flink 1.20 job, DataStream API. It computes the average and maximum temperature per refrigerated truck and hour:

```java
readings                                              // watermark: max event time minus 5 minutes
    .keyBy(Reading::truckId)
    .window(TumblingEventTimeWindows.of(Duration.ofHours(1)))
    .aggregate(new AvgMaxTemp(), new AddTruckAndHour())
    .addSink(JdbcSink.sink("INSERT INTO truck_hour_temp (truck_id, hour_start, avg_c, max_c) VALUES (?, ?, ?, ?)", ...));
```

4,000 trucks, one reading every 30 seconds. The accumulator is about 200 bytes per truck and hour. Two groups use the table:

- Dispatch looks at the last hour and calls the driver if it was too warm. They need the row within 10 minutes of the end of the hour.
- Quality issues a certificate per delivery, on the third day after it, and an auditor can ask for the readings behind it.

The problem: 0.3% of the hours in the table don't match the logger files that trucks upload at the depot. Those trucks were in areas with no coverage and sent their readings when they got back, in the last year up to 44 hours later. In three cases it took more than five days.

The quality manager's request is "wait 48 hours before closing each hour, so that the data is complete". Decide what we do and send me the changes to the job, plus a short reply to the quality manager, who is not technical.
