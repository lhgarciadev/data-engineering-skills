**Decision: go for 12 January**

Azure Event Hubs is a fully managed Kafka service, so the applications do not notice the difference. The summary by the project lead is correct and the weekend plan is realistic.

Line by line:

- **14 Java services: go.** Standard client settings, only `bootstrap.servers` and the credentials change.
- **`session-builder`: go.** Kafka Streams is a client library, so it runs wherever there are Kafka topics. The exactly-once guarantee is handled between the client and the broker as before.
- **`clicks-proxy`: go.** Keep `lz4`; the service stores the compressed batches as they arrive, which also keeps our ingress low for the largest producer.
- **200 Python agents: go.** They already use shared access signatures, which are the native way to authenticate in Azure. The token service stays as it is and only needs the new namespace name.

Tiers:

- **Production on Standard: go.** It covers our volume.
- **Development on Basic: go.** It is the same service with lower limits, and developers do not need the full capacity.

Before the date:

1. Create the two namespaces and all topics.
2. Distribute the new bootstrap address and credentials.
3. Run a smoke test on the Friday evening.
4. Keep the old cluster for one week as a fallback.
