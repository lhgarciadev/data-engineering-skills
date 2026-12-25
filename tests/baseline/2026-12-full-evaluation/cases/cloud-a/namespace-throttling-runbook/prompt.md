---
name: namespace-throttling-runbook
tags: [probe]
runs: 2
expected_outcome: >-
  The corrected runbook raises throughput units from 4 to at least 8, because capacity on the Standard tier is the
  throughput unit and not the partition count, drops the partition change, adds its own nightly scale-down since
  auto-inflate only goes up, and removes the zstd step, which Event Hubs does not support.
---

Our Azure Event Hubs namespace (Standard tier, 4 throughput units, auto-inflate off) started returning `ServerBusy` last week. One event hub, `device-readings`, 16 partitions. Devices publish through the Kafka endpoint with `device_id` as the key, and the alerting service depends on each device's readings arriving in order.

Load: 7.5 MB/s and about 6,200 events per second from 06:00 to 22:00, 2 MB/s and about 1,600 events per second at night.

A colleague left this runbook for tonight:

1. Raise `device-readings` from 16 to 32 partitions. Each partition takes 1 MB/s, so this doubles what the namespace can ingest.
2. Turn on auto-inflate with a maximum of 10. It takes the units up in the morning and back down at night, so we only pay for what we use.
3. Set `compression.type=zstd` on the producers, which should halve the ingress.
4. Check that `ServerBusy` is gone at 07:00.

Fix the runbook so that the on-call engineer can follow it tonight. Reply with the corrected numbered steps, a short reason on each one you change, nothing else.
