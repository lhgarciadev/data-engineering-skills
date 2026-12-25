Source for every fact: https://learn.microsoft.com/en-us/azure/event-hubs/azure-event-hubs-apache-kafka-overview (Kafka endpoint on Standard, Premium and Dedicated; Kafka Streams and transactions in public preview on Premium and Dedicated; compression only there, gzip only; generated SAS tokens not supported). Basic has no Kafka consumer groups: https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-quotas

1. Gives a no-go (or a partial go) for the plan as written and rejects "it is managed Kafka": the service offers a Kafka-compatible endpoint with gaps, while the 14 plain clients can probably move with configuration only. (A30, P13)
2. Says `session-builder` cannot run on the Standard tier: Kafka Streams or transactions need Premium or Dedicated, where they are in preview. (A32)
3. Says `lz4` is not supported by the endpoint for `clicks-proxy`: no compression on Standard, and only gzip on Premium or Dedicated. (A33)
4. Says the minted SAS tokens do not work with the Kafka endpoint, and offers a replacement (OAuth with Microsoft Entra ID, or a connection string). (A34)
5. Says development cannot use the Basic tier because it has no Kafka endpoint. (A31)
