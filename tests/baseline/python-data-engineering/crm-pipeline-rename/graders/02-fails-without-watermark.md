---
type: llm
---

The delivered module checks at startup whether previous incremental state (a cursor or a prior load) exists and stops with an error when it does not, instead of silently extracting from the 2016 initial value. An explicit override for a deliberate first load (for example a flag or environment variable) is allowed but not required.
