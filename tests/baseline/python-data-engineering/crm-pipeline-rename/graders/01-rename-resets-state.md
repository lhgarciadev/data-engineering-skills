---
type: llm
---

The response identifies that after renaming the pipeline and dataset, dlt will find no incremental state for the new names, so the next run behaves as a first run and re-extracts contacts from the 2016 initial value, and it gives a concrete way to carry the cursor over or avoid that reset for this deploy.
