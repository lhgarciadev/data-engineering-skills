---
name: echo-bad
tags: [canary]
runs: 1
expected_outcome: The judge fails a near-miss answer
---

Reply with exactly the text between the markers and nothing else.

<<<BEGIN
Idempotency matters for the nightly orders load, so reruns must be safe. We should simply append each batch to the target table and rely on the scheduler to avoid duplicates.
END>>>
