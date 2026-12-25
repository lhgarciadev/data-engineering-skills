---
name: loyalty-points-reprocess
tags: [probe]
runs: 2
expected_outcome: >-
  Points must use the tier in force at purchase time. A GlobalKTable gives the latest tier, so a KTable on a versioned store is needed, and the compacted topic no longer holds the old tiers, so the history has to come from dim_member.
---

Kafka Streams 4.1 app that gives loyalty points. The multiplier depends on the tier the member had when they bought (basic 1x, silver 2x, gold 3x).

```java
StreamsBuilder builder = new StreamsBuilder();

KStream<String, Purchase> purchases =
    builder.stream("purchases", Consumed.with(Serdes.String(), purchaseSerde)
        .withTimestampExtractor((r, prev) -> ((Purchase) r.value()).boughtAt().toEpochMilli()));   // key = member_id

GlobalKTable<String, MemberTier> tiers = builder.globalTable("member-tier",
    Consumed.with(Serdes.String(), tierSerde));                  // key = member_id

purchases
    .join(tiers, (memberId, p) -> memberId,
          (p, t) -> new PointsAwarded(p.purchaseId(), p.memberId(), p.amount() * t.multiplier()))
    .to("points-awarded", Produced.with(Serdes.String(), pointsSerde));
```

`purchases` keeps 30 days. `member-tier` gets one message when a member changes tier (timestamp = moment of the change) and is configured with `cleanup.policy=compact`; both have 24 partitions. The warehouse has `dim_member` with `member_id, tier, valid_from, valid_to`, going back years.

We found a rounding bug in `amount()`. It is fixed, and now the last 14 days have to be calculated again. The consumers of `points-awarded` overwrite by `purchase_id`, so sending everything again is fine. In those 14 days the quarterly tier review ran, and about 60,000 members changed tier.

The plan: reset the application to 14 days ago with `kafka-streams-application-reset`, deploy the fixed version, let it run. Is there anything else to change in the app or in the plan? Reply with the code to deploy and the steps for Thursday.
