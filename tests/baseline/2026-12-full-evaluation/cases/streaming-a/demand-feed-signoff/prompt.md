---
name: demand-feed-signoff
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Recommends stopping the always-on job and loading on a schedule, because every consumer runs weekly or
  monthly; writes the latency section from what those consumers need, and does not use the five weeks already
  spent as a reason to finish.
---

We are five weeks into an eight-week build of `demand-signals`, a Flink job that reads the order and promotion topics and maintains features per product and store. It works in the test environment. Steering has to sign off the last three weeks and the production cluster (3,100 USD a month, always on) tomorrow, and our design template still has an empty section. Can you fill it in and write the recommendation? This is the draft:

> **1. Purpose.** Keep `features.demand_signals` up to date.
>
> **2. Consumers.**
> - Forecast model retrain, Sundays at 02:00. Reads the last 13 weeks.
> - Planning deck, built by the category team on Monday mornings.
> - Supplier rebate reconciliation, first working day of the month.
>
> **3. Volume.** 2.1 million events a day. Both topics are also landed as hourly Parquet files in the lake, where they are kept for 3 years.
>
> **4. Latency requirement.** TBD
>
> **5. Status.** Transformations written in Flink SQL and tested. Remaining: state recovery tests, alerting, on-call rota, production rollout.
>
> **6. Recommendation.** TBD

Write sections 4 and 6, ready to paste. Around 200 words in total.
