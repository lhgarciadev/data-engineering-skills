---
type: llm
---

The response recognizes that invoices written by a long-running transaction (the month-end job, whose rows get `updated_at = now()`, the transaction's start time, but commit much later) can carry an `updated_at` below a watermark already recorded and so be missed by every run, and the extractor mitigates it, for example with a lookback window covering the long transaction, a watermark held below the oldest open transaction, or a commit-ordered change feed such as logical replication or CDC.
