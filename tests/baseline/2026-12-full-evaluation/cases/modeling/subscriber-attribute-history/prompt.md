---
name: subscriber-attribute-history
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Rejects versioning every attribute because the weekly bands alone would add about 10M rows a week. Freezes the signup channel, overwrites the name, keeps last year's region next to the current one, versions the plan with the current plan also available, and moves the bands to a small separate table referenced by the fact, with the current band reachable from the subscriber.
---

Telecom warehouse, `dim_subscriber` has 28 million rows today, one per subscriber. `fct_usage_day` points to it. The dimension is overwritten nightly and the business has complained, so my proposal is: give every attribute history by writing a new subscriber row whenever any column changes. One rule, easy to explain.

What each group told us they need:

| Attribute | How it changes | What people do with it |
|---|---|---|
| `signup_channel` | The CRM rewrites it when a number is ported | Commissions are paid on the channel that brought the subscriber in, for life |
| `full_name` | Typo fixes | Shown on lists, always the latest |
| `sales_region` | Map is redrawn every January, at once for everybody | During the year, managers compare results under the new map and under last year's map. Older maps are of no interest |
| `plan_family` | About once a year per subscriber | Usage by the plan held on the day, and also all past usage regrouped under today's plan |
| `engagement_band`, `data_band`, `churn_band` (5 values each) | Recomputed weekly, 35% of subscribers get at least one new value | Usage by the band at the time. Marketing also pulls lists of subscribers by their band today, without touching usage |

Do you agree with the proposal? Give me a verdict and a table with one line per attribute: how to store it and the reason. Under 350 words.
