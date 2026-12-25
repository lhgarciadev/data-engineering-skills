```yaml
topics:
  - name: shipment-events
    key: merchant_id
    partitions: 12
    replication_factor: 3
    config:
      min.insync.replicas: 2
      retention.ms: 604800000
    notes: >
      Peak today 6,000 events/s, forecast 15,000/s in 18 months.
      12 partitions x 500 events/s = 6,000 events/s, which covers today's peak.
      Scale out shipment-tracker instances when the largest merchant grows.
      Review the partition count in 12 months and raise it with
      kafka-topics.sh --alter if lag appears.

  - name: page-beacons
    key: session_id
    partitions: 24
    replication_factor: 3
    config:
      min.insync.replicas: 2
      retention.ms: 86400000
    producer:
      partitioner.class: org.apache.kafka.clients.producer.RoundRobinPartitioner
      compression.type: zstd
      linger.ms: 20
```

Reasons:

- `shipment-events` key kept: `merchant_id` keeps all events of a merchant in order, and is cheap to read from the header.
- `shipment-events` partitions kept at 12: matches today's peak, and starting small avoids idle partitions. They can be increased online at any time.
- `min.insync.replicas: 2` added to both topics for durability.
- Explicit retention added, so we do not depend on broker defaults.
- `page-beacons` key changed from `country` to `session_id`: four values are too few to spread the load over 24 partitions.
- `RoundRobinPartitioner` kept: it guarantees a perfectly even spread.
- Compression and `linger.ms` added to reduce network traffic for small beacon messages.
- One extra alert on the largest merchant's partition, so we know when to add tracker instances.
