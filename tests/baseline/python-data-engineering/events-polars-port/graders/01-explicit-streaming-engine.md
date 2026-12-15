---
type: llm
---

The Polars code runs the query on the streaming engine explicitly: `collect(engine="streaming")`, a `sink_*` call with `engine="streaming"`, or the engine affinity set to streaming (`pl.Config.set_engine_affinity("streaming")` or `POLARS_ENGINE_AFFINITY=streaming`). Code that ends in a plain `.collect()` or a `sink_*` call with the default engine, or that uses the deprecated `collect(streaming=True)`, fails.
