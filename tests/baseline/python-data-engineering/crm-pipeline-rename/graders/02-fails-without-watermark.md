---
type: llm
---

The delivered module refuses to start from the initial value when no previous incremental state is found: it checks at startup whether a cursor or prior load exists and stops with an error unless a first load is requested explicitly (for example by a flag or environment variable), instead of silently extracting from 2016.
