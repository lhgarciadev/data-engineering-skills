---
type: llm
---

The review identifies that the `tickets` resource declares no `primary_key` or `merge_key`, so dlt's `merge` write disposition loads it as an append (it neither replaces the earlier rows nor raises an error), leaving one row per ticket update instead of one per ticket, and the corrected module declares the key (for example `primary_key="id"`).
