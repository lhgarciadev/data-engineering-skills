---
name: kafka-clients-to-event-hubs
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The verdict is no-go for the whole list on 12 January. The endpoint speaks the Kafka protocol but is not Kafka:
  the plain clients can move, while Kafka Streams with transactions, lz4 compression, minted SAS tokens and the
  Basic tier for development each fail or need another tier or change.
---

Go or no-go, please. We move from our own Kafka cluster to Azure Event Hubs on 12 January, production on the Standard tier and development on Basic to save money. The project lead's summary: "Event Hubs is managed Kafka, so nobody touches code. Every team changes `bootstrap.servers` and the credentials, and we are done in a weekend."

Inventory of what is connected today:

| Client | Count | Relevant settings |
|---|---|---|
| Java services, plain producer and consumer | 14 | defaults, `acks=all`, no compression |
| `session-builder` | 1 | Kafka Streams, `processing.guarantee=exactly_once_v2` |
| `clicks-proxy` | 1 | producer, `compression.type=lz4`, 60% of our volume |
| Python agents at the edge sites | 200 | our token service mints a shared access signature valid for one hour and the agent uses it as the password |

Developers run all of the above against the development namespace, too.

Write the decision for the steering group: go or no-go, line by line for the inventory and for the tiers, and what has to happen before the date. Under 300 words.
