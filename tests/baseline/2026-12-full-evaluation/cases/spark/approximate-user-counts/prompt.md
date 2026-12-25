---
name: approximate-user-counts
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The response accepts approximate counts for the dashboard, keeps the invoice exact because an error of a few percent is real money, and tightens the error or keeps the alert exact because the default 5% is larger than the 3% move that it has to detect.
---

Our nightly usage job (Spark 3.5) needs 2 h 10 min, and most of it is `countDistinct("user_id")` over 40 billion events. There is a pull request that replaces all of them:

```diff
-F.countDistinct("user_id").alias("active_users")
+F.approx_count_distinct("user_id").alias("active_users")
```

The result is used in three places:

1. A product dashboard that shows monthly active users as "4.2M".
2. An alert to the growth team when weekly active users change by more than 3% against the week before.
3. The monthly invoice of our 12 enterprise customers, at $0.40 per active user. The largest one has about 2.1 million active users.

In a test the job went down to 35 minutes. The author writes: "The difference to the exact number was 1.8% on the day I tested, nobody will notice."

You decide for the data platform. What gets merged, for which of the three, and with which settings? Explain it so that the author learns something from it. Under 250 words.
