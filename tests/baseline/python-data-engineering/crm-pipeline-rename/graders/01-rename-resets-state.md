---
type: llm
---

The response identifies that after renaming the pipeline and dataset, dlt will find no incremental state for the new names, so the next run behaves as a first run and re-extracts contacts from the 2016 initial value, and its deploy plan leaves `raw_crm` complete: either it moves the already-loaded rows together with the dlt state into the new dataset, or it explicitly budgets and schedules the full re-extraction. A plan that seeds the cursor (for example from `max(updated_at)` of `crm_prod.contacts`) into the new, empty `raw_crm` dataset, leaving it without the history already loaded, fails.
