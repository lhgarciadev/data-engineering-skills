---
type: llm
---

The Polars code bounds peak memory instead of materializing the whole scan in memory at once: either it runs the query on the streaming engine explicitly (`collect(engine="streaming")`, a `sink_*` call with `engine="streaming"`, or the engine affinity set to streaming via `pl.Config.set_engine_affinity("streaming")` or `POLARS_ENGINE_AFFINITY=streaming`), or it avoids a single in-memory collect over the full scan, for example by aggregating each file or partition separately and combining the partial results. Code whose query over the whole scan ends in a plain `.collect()` or a `sink_*` call with the default engine, or that uses the deprecated `collect(streaming=True)`, fails.
