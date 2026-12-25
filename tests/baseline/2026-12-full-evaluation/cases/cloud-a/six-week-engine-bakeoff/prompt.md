---
name: six-week-engine-bakeoff
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The answer turns the plan around. The engine can be replaced by re-running jobs on the same data, so it gets a
  short time box; the 140 TB of history, its format and the way out of the vendor are decided first, with an open
  table format on storage the company controls and an export path checked before signing.
---

Please review this plan before I present it. Two engineers, six weeks, and at the end we sign a three-year contract for our new analytics platform. We hold 140 TB of transaction history (nine years, we must keep ten), growing about 2 TB a month, and roughly 30 downstream consumers read it by table name.

| Week | Work |
|---|---|
| 1 to 2 | Benchmark Spark on the three candidate platforms (TPC-DS plus our five heaviest jobs) |
| 3 | Benchmark two SQL engines on the same jobs |
| 4 | Tune the winner, compare node types |
| 5 | Second round with the tuned settings, cost per job |
| 6 | Choose the engine, start loading the history |

Notes in the plan:

- "Storage: we use whatever native table format the winning platform brings. Not worth a meeting, we can convert later if we need to."
- "Leaving the platform: out of scope, we have not even arrived yet."

Tell me what you would change and give me the new week-by-week table. Under 350 words.
