The plan is good and the app is nearly ready. The join does not need changes: the GlobalKTable is loaded completely before processing starts, so each purchase finds its member's tier, and there are no co-partitioning issues.

Code to deploy: the version with the fixed `amount()`. I would only make the join tolerant to members with no tier:

```java
purchases
    .leftJoin(tiers, (memberId, p) -> memberId,
          (p, t) -> new PointsAwarded(p.purchaseId(), p.memberId(),
                                      p.amount() * (t == null ? 1 : t.multiplier())))
    .to("points-awarded", Produced.with(Serdes.String(), pointsSerde));
```

Steps for Thursday:

1. Stop all instances of the application.
2. Run `kafka-streams-application-reset` with `--input-topics purchases --by-duration P14D`.
3. Clear the local state directory on each instance so the global table is built again from `member-tier`. The topic is compacted, so it always has the tier of every member and this takes only a few minutes.
4. Deploy the fixed version and start with one instance, then scale to the usual number.
5. Watch the lag on `purchases` until it reaches zero and compare the total of points per day against the previous figures. Expect small differences caused by the rounding fix.
6. Tell the consumers that they will receive the 14 days again; since they overwrite by `purchase_id`, nothing else is needed.
