---
name: vault-load-window
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Recommends deriving the keys from the business keys, because the wait is caused by looking up ids of the parent, so the three steps can run side by side and the run is bounded by the longest one (130 minutes, inside the 180 window). Accepts slower joins as the price and settles the hashing rule first because it is expensive to change.
---

Our Data Vault (Snowflake) misses its window. Hubs, links and satellites get their ids from sequences: a satellite load looks up the id of its hub row, a link load looks up both. So the DAG runs the steps in order:

| Step | Duration |
|---|---|
| Hubs | 55 min |
| Links | 80 min |
| Satellites | 130 min |
| Total | 265 min |

The window is 180 minutes, and nine more sources arrive this year. The largest satellite has 2.4 billion rows. There are two proposals:

1. **Larger warehouse**, two sizes up for the whole run. The test took the total from 265 to 225 minutes, for about USD 6,000 more a month.
2. **Hash keys**, computed from the business keys in staging. Estimated at five weeks for two engineers, including the conversion of the existing tables. My lead is against it: "it is only another way to number rows, and joins on text will be slower than joins on integers".

I have to present one of them on Friday. Give me the recommendation and the arguments, including the answer to my lead. Under 280 words.
