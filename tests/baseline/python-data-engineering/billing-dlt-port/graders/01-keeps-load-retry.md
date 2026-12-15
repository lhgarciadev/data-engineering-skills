---
type: llm
---

The ported module still retries a load that fails on a transient warehouse error (such as the Sunday-night connection drops): it wraps `pipeline.run` or the load step in a bounded retry with backoff, for example tenacity with dlt's `retry_load` helper or a retry loop. A port that calls `pipeline.run` once with no retry around it fails, whatever it says about dlt handling retries.
