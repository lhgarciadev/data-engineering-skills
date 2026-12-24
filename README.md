# data-engineering-skills

Skills for data engineering work. Four are short pre-write gates (`python`, `spark`, `quality`, `project-structure`): each gate covers a decision a strong model was measured getting wrong without it. An entry-point skill, `data-engineering`, handles work that spans several domains. Works across Claude Code, Codex CLI, Gemini CLI, and GitHub Copilot CLI.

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
| `spark-data-engineering` | Gates for Spark jobs: whether the input needs a cluster at all before another Spark job is written, and Adaptive Query Execution's skew-join handling before a join is salted by hand |
| `project-structure-data-engineering` | Gate for a data job's `pyproject.toml`: `requires-python` bounded to the minor version the deployment runtime ships |
| `quality-data-engineering` | Gate for loaders that skip bad rows: rejected rows go to a quarantine destination and the run fails or alerts above a stated tolerance |

There are no reference skills for SQL, modeling, orchestration, streaming or cloud infrastructure: every case written for them was answered well without a skill, so the five that existed were retired. See `docs/` for the design specs. The cases behind each gate, and the probes that found nothing to fix (including analytics and AI work), are recorded in `tests/baseline/`.

Every gate skill's identifier ends in the `-data-engineering` suffix, leading with its domain word (the orchestrator is just `data-engineering`), so none of them collide with unrelated `python`/`sql`/etc. skills you may already have installed elsewhere — `~/.claude/skills/` and `~/.agents/skills/` are flat, shared namespaces. The plugin itself is named `dataforge` — kept distinct from the orchestrator's `data-engineering` so a marketplace install never doubles up as `dataforge:data-engineering` colliding with anything.

## Updating

Since skills are symlinked, `git pull` in this repo updates them everywhere instantly — no reinstall needed.
