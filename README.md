# data-engineering-skills

Skills for data engineering work, in two kinds. Four are short pre-write gates (`python`, `spark`, `quality`, `project-structure`): each gate covers a decision a strong model was measured getting wrong without it. Five are domain references (`sql`, `modeling`, `pipelines-architecture`, `streaming`, `iac-cloud`). An entry-point skill, `data-engineering`, handles work that spans several of them. Works across Claude Code, Codex CLI, Gemini CLI, and GitHub Copilot CLI.

## Install

Clone this repo, then symlink each skill folder into your runtime's personal skills directory:

```bash
git clone <this-repo-url> ~/data-engineering-skills
for skill in ~/data-engineering-skills/skills/*/; do
  name=$(basename "$skill")
  ln -s "$skill" ~/.claude/skills/"$name"   # Claude Code
  ln -s "$skill" ~/.agents/skills/"$name"   # Codex CLI, Gemini CLI, Copilot CLI (shared path)
done
```

Claude Code users who prefer the plugin/marketplace flow instead of manual symlinks can install the `dataforge` plugin via `.claude-plugin/plugin.json` — see Claude Code's plugin docs for adding a local/git marketplace source.

## Skills

| Skill | Covers |
|---|---|
| `data-engineering` | Orchestrator — routes a cross-domain task to the relevant skill(s) below, prunes what comes back by cost of reversal, and synthesizes; also the entry point for judging whether a design is larger than its requirements justify |
| `python-data-engineering` | Gates for ingestion code: build vs buy before an extractor for a new source system, full reload vs watermark for each table, watermark state that outlives the run, stopping at startup when a renamed pipeline finds no watermark, and a timeout on every HTTP request added |
| `sql-data-engineering` | Query optimization, window functions, CTEs, joins, aggregation, execution plans, and indexing across major SQL engines |
| `spark-data-engineering` | Gates for Spark jobs: whether the input needs a cluster at all before another Spark job is written, and Adaptive Query Execution's skew-join handling before a join is salted by hand |
| `pipelines-architecture-data-engineering` | Pipeline orchestration architecture — orchestrator choice (Airflow, Dagster, Prefect), DAG design and task granularity, idempotency and backfills, data-aware scheduling, deployment topology, dbt project architecture, and Airflow-specific patterns (trigger rules, branching, sensors, dynamic task mapping) |
| `project-structure-data-engineering` | Gate for a data job's `pyproject.toml`: `requires-python` bounded to the minor version the deployment runtime ships |
| `quality-data-engineering` | Gate for loaders that skip bad rows: rejected rows go to a quarantine destination and the run fails or alerts above a stated tolerance |
| `modeling-data-engineering` | Dimensional modeling (star/snowflake schemas, grain, additivity, fact table types), SCD and dimension patterns (conformed, bridge, junk, role-playing, late-arriving), modeling methodology choice (Inmon vs. Kimball vs. Data Vault), Data Vault 2.0 (hubs/links/satellites, hash keys), modern lakehouse modeling (medallion, One Big Table), and modeling for access patterns (NoSQL single-table design, event/stream modeling, bitemporal modeling) |
| `streaming-data-engineering` | The append-only log and partitioning (topics, offsets, partition keys, acks/ISR, retention vs. compaction), event time vs. processing time, windows and watermarks, state and checkpointing, delivery semantics and exactly-once, stream-stream and stream-table joins, CDC as a stream, and Lambda vs. Kappa with replay |

| `iac-cloud-data-engineering` | Managed-service selection and the six axes that decide it, sizing and the cost shape (per-hour, per-request, per-GB-scanned, per-GB-stored, egress), service identity, network placement and encryption around a data store, infrastructure code for resources that hold state, and the five platform archetypes |

All 9 domain skills are shipped. See `docs/` for the design specs. The cases behind each gate, and the probes that found nothing to fix (including analytics and AI work), are recorded in `tests/baseline/`.

Every domain skill's identifier ends in the `-data-engineering` suffix, leading with its domain word (the orchestrator is just `data-engineering`), so none of them collide with unrelated `python`/`sql`/etc. skills you may already have installed elsewhere — `~/.claude/skills/` and `~/.agents/skills/` are flat, shared namespaces. The plugin itself is named `dataforge` — kept distinct from the orchestrator's `data-engineering` so a marketplace install never doubles up as `dataforge:data-engineering` colliding with anything.

## Updating

Since skills are symlinked, `git pull` in this repo updates them everywhere instantly — no reinstall needed.
