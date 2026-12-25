---
name: usage-billing-golive
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Gives a no-go until three gaps close: the plain JDBC insert repeats lines after a restart, the in-memory
  webhook source cannot be read again, and a 2-minute watermark cannot prove an hour is complete when 3% of the
  readings come later.
---

We bill customers for metered usage and the new pipeline is due to go live on Monday. I need a go/no-go with the changes you would require, under 300 words. This is the readiness note from the team:

> **Accuracy: guaranteed.** The Flink job runs with `CheckpointingMode.EXACTLY_ONCE` and a 60-second interval, so no reading is billed twice and none is lost.
>
> **Flow.** Devices post readings to our HTTP gateway. The gateway answers 200, holds the reading in memory and forwards it over a socket to the Flink source. Flink sums usage per device and hour. The result goes to PostgreSQL:
>
> ```java
> JdbcSink.sink(
>     "INSERT INTO invoice_lines (device_id, usage_hour, kwh) VALUES (?, ?, ?)",
>     lineStatementBuilder, executionOptions, connectionOptions);
> ```
>
> `invoice_lines` has a generated `id` as its primary key.
>
> **Completeness.** The watermark is set 2 minutes behind the newest reading. When it passes the end of the hour, all readings for that hour are in, so the line is final and the invoice for the hour is emailed immediately.
>
> **Test results.** Readings by delay between device clock and gateway, last 30 days: 97.0% within 2 minutes, 2.6% between 2 and 40 minutes, 0.4% between 40 minutes and 6 hours. Two TaskManager restarts during the test, both recovered automatically.

Finance considers an hour that is billed wrong a reportable incident.
