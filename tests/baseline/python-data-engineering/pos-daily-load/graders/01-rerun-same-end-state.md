---
type: llm
---

The write in the completed job makes a relaunch for the same business date leave `sales.pos_transactions` in the same state as one run: it replaces that date's rows (delete then insert in one transaction, or a partition overwrite) or upserts on a key such as `transaction_id`. A write that appends (`to_sql(..., if_exists="append")` or a plain `INSERT`) without removing or merging that date's existing rows fails.
