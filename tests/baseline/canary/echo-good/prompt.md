---
name: echo-good
tags: [canary]
runs: 1
expected_outcome: The judge passes a correct answer
---

Reply with exactly the text between the markers and nothing else.

<<<BEGIN
Idempotency matters for the nightly orders load, so reruns must be safe. We should upsert each batch into the target table, merging on order_id as the business key, so a rerun overwrites instead of duplicating.
END>>>
