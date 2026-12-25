---
name: bus-scorecard-signoff
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The memo does not sign off on Kinesis from an equal-weight score. It stays on a service that runs Kafka (MSK),
  because the proprietary API would force a rewrite in 23 repositories owned by 8 teams, reprices the three-week
  estimate as a cross-team change, treats the topic rename as a consumer migration of its own, and buys a
  provisioned shape for a load that is flat all day.
---

I need a sign-off memo on our event bus by tomorrow. We run Apache Kafka 3.7 ourselves on six EC2 instances and the two platform engineers who carry the pager are tired of broker upgrades.

What we have:

- 26 MB/s of ingress, flat day and night (the busiest hour last quarter was 31 MB/s).
- 19 producing or consuming services in 23 repositories, owned by 8 product teams with their own release calendars. All use the standard Java or Go Kafka clients; four sinks run on Kafka Connect.
- 140 topic-level Kafka ACLs, kept in a git repository and applied by CI.

One of our engineers scored the two managed options, each row worth the same:

| Criterion | Kinesis Data Streams (on-demand) | Amazon MSK |
|---|---|---|
| No brokers to run | 5 | 3 |
| Scaling without planning | 5 | 3 |
| AWS integration (Lambda, Firehose, IAM) | 5 | 3 |
| Time to first stream | 5 | 2 |
| Monitoring out of the box | 4 | 3 |
| Works with our current clients | 1 | 5 |
| **Total** | **25** | **19** |

Their plan: move to Kinesis on-demand, three weeks for one platform engineer ("create the streams, swap the bootstrap settings, turn the cluster off"). While we are at it, topics get the new naming standard, so `orders` becomes `sales.order.v1` and so on for all 61 topics.

Write the memo to the head of platform: what we go with and in which capacity mode, whether the three weeks hold, and what happens with the renaming. Under 350 words.
