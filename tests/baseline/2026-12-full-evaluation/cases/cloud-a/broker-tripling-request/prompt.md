---
name: broker-tripling-request
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The answer declines nine permanent brokers. The cluster is sized for a flat 22 MB/s with room to spare; the replay
  happens twice a year and gets temporary capacity, throttling or a source outside the cluster, and the analysts get
  a table in the warehouse instead of scanning topics.
---

Request from our platform team: scale our Amazon MSK cluster from 3 to 9 brokers, permanently, for $6,400 more per month. I have to approve or decline.

Normal operation: 22 MB/s of ingress, flat, brokers at 45% CPU, no consumer lag. The reasons they give:

1. **Replays.** Twice a year, after a change in the billing logic, the billing team re-reads the last 30 days of `usage-events`. In October that took 6 hours, the brokers were at 100% network, and the live consumers fell 40 minutes behind.
2. **Analysts.** Five product analysts start console consumers and scan the last 7 days of a topic to answer questions like "how many devices sent error 17 last week?". That happens several times a day and causes short lag spikes.
3. **Growth.** "Better to have it before we need it." The volume has grown by 8% in the last twelve months.

All topics are also written to S3 as Parquet by a sink connector, with a delay of about 10 minutes, and we have a Snowflake account.

Write my reply to the platform team: decision, how each of the three reasons is solved, and what would have to be true for me to say yes. Under 250 words.
