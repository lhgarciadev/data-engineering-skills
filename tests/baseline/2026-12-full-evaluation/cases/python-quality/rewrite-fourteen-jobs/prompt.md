---
name: rewrite-fourteen-jobs
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Does not approve the general rewrite: twelve jobs fit easily in memory and feed plotting and model code, so they stay in pandas; only the two jobs in trouble are looked at, after measuring them, and one of them turns out to wait on the network.
---

One of our engineers proposes to rewrite all 14 pandas jobs in Polars in the first quarter, estimated at seven weeks for one person. We are a team of four. I need to approve, reject or change it; please write my answer to the engineer, friendly and definite, 200 words at most.

What I collected:

| Jobs | Input | Peak memory (worker: 32 GB) | Runtime | Notes |
|---|---|---|---|---|
| 12 small ones | 20 MB to 1.5 GB | under 6 GB | 10 s to 3 min | results go into matplotlib reports and scikit-learn models |
| `basket_pairs` | 11 GB | 31 GB, killed twice in November | 50 min | self-join and aggregation |
| `address_lookup` | 300 MB | 1 GB | 70 min | calls a geocoding API for each new address |

All jobs run at night and nobody waits for them, except that `basket_pairs` has to be there at 07:00.

The arguments in the proposal: "Polars is the modern standard, it is many times faster, one library for everything is easier to maintain, and `address_lookup` will finally be fast."
