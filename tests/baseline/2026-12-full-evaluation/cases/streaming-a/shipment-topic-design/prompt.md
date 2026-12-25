---
name: shipment-topic-design
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Keys shipment-events by shipment_id because order is needed per shipment, shows that one merchant would
  overload a single partition that extra consumers cannot relieve, sizes partitions for the forecast now, and
  leaves page-beacons without a key on the default partitioner.
---

This topic design goes live next week and the platform team wants my approval. Please send back the corrected spec, with one line of reasoning per change. Kafka 4.x, Java producers.

```yaml
topics:
  - name: shipment-events
    # created, picked, loaded, out_for_delivery, delivered, returned
    key: merchant_id            # already in the request header, no need to parse the body
    partitions: 12
    replication_factor: 3
    notes: >
      Consumer is shipment-tracker, which moves each shipment through its states
      and rejects a transition that arrives out of sequence.
      Peak today 6,000 events/s, forecast 15,000/s in 18 months.
      One tracker instance handles about 500 events/s.
      Our largest merchant is 38% of the volume. If it outgrows its share we add
      tracker instances, and we can raise the partition count later when needed.

  - name: page-beacons
    # anonymous page timing samples, only ever averaged per hour
    key: country                # 4 countries; every topic should have a key
    partitions: 24
    replication_factor: 3
    producer:
      partitioner.class: org.apache.kafka.clients.producer.RoundRobinPartitioner
    notes: >
      Order does not matter. Round robin is there to keep the partitions level.
```

There are about 2 million shipments in flight at any time. Reply with the YAML and the reasons, nothing else.
