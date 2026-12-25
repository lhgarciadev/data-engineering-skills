---
name: three-workloads-one-price-model
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The answer prices each workload by its shape: the constant ELT on slots because 504 dollars a day beats 875, the
  short event-driven loads on demand because they are idle nearly all day, and the analysts on a reservation with a
  maximum. It corrects the claim that slot capacity is billed by the full hour.
---

We have to choose the BigQuery pricing model for three projects and the draft says "on-demand for everything". Prices for our region: $6.25 per TiB on demand, $0.06 per slot-hour with autoscaling and no commitment. Our monthly budget for the analysts is $3,000.

| Project | How it runs | Numbers |
|---|---|---|
| `elt-core` | scheduled transformations, around the clock, volume known weeks ahead | 140 TiB scanned per day, about 350 slots in use at any time |
| `partner-loads` | a partner drops a file, a check runs | 10 to 15 times a day, 40 seconds each, 8 GiB scanned, 300 slots |
| `analyst-lab` | 30 analysts, ad-hoc queries | last month between 4 and 61 TiB per day, no pattern |

From the draft:

> Capacity pricing is sold per slot-hour, so a 40-second job pays for a full hour. That rules it out for anything that is not running all day. For `elt-core` we stay on demand too, because one model for all projects is easier to explain. For `analyst-lab` we send a weekly report with the cost per person.

Write the decision that replaces the draft: one model per project with the calculation behind it, and a sentence about the claim on slot-hours. Under 300 words.
