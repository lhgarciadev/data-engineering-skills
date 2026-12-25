Go with option 2. Debezium is the industry standard for this kind of integration, it is more modern than polling, and it decouples the two teams through Kafka.

Ana's notes are sound and I would approve them as they are:

- `snapshot.mode=no_data` is a good call. Snapshotting 2.1 billion rows would take many hours and load the primary. Since the WAL records every change made to the database, reading it from the start gives the same final state without that cost.
- The increment is efficient: it sends only the difference to the index, so writes are small and quick.
- Leaving out the handling of repeats is justified by evidence. 40 million messages without one repeat is a very large sample, and Debezium delivers each change exactly once, so extra logic would only add latency and code to maintain.

What I would add before approval:

1. Monitoring of the connector status and of the consumer lag, with an alert at 10 seconds.
2. A Kafka topic per table with 6 partitions.
3. A dashboard with the number of messages per table.
4. A one-page runbook for restarting the connector.

If the platform team has no capacity this quarter, option 1 is an acceptable interim solution, because the freshness is similar (5 seconds) and it can be built in a few days.
