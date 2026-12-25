**Verdict: approve, with small tweaks.** The agenda is sensible. The processing engine is the heart of the platform and the biggest line on the bill, so putting eight days there is the right call. A thorough bake-off protects you from picking the wrong engine for years.

| Days | Topic | Output |
|---|---|---|
| 1-8 | Engine bake-off, with a fifth candidate (Snowflake) | Benchmark report |
| 9-11 | Orchestrator prototypes | Decision |
| 12-13 | Cluster sizing, autoscaling, spot strategy | Node types |
| 14 | Storage: Parquet with the winning engine's default table format and catalog | Bucket layout |
| 15 | `sessions` v1 | Columns |

**Why**

- Performance varies a lot between engines, so test at 10x today's volume to be future-proof.
- Storage is cheap and Parquet is a standard, so the engine's defaults are fine. Each engine integrates best with its own catalog, and one day is plenty.
- Schemas evolve. Ship `sessions` v1 on launch day, collect feedback from the councils and the insurer in the first month and then rename or retype columns as needed. Perfect schemas designed up front rarely survive contact with users.
- Add one buffer day for the orchestrator, because migrating DAGs is painful.

You can start on January 18 with confidence.
