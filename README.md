# data-engineering-skills

Skills for data engineering work. Four are short pre-write gates (`python`, `spark`, `quality`, `project-structure`): each gate covers a decision a strong model was measured getting wrong without it. An entry-point skill, `data-engineering`, handles work that spans several domains, and `researching-data-tools` checks facts about tools against their official sources. Works across Claude Code, Codex CLI, Gemini CLI, and GitHub Copilot CLI.

## Install

**Claude Code**, as a plugin:

```bash
claude plugin marketplace add lhgarciadev/data-engineering-skills
claude plugin install dataforge@dataforge
```

**Codex CLI, Gemini CLI and Copilot CLI**, or Claude Code without the plugin: clone the repo and symlink each skill. Use one method per runtime, so no skill loads twice.

```bash
git clone https://github.com/lhgarciadev/data-engineering-skills.git ~/data-engineering-skills
target=~/.agents/skills   # shared by Codex, Gemini and Copilot; for Claude Code use ~/.claude/skills
mkdir -p "$target"
for skill in ~/data-engineering-skills/skills/*/; do
  ln -s "${skill%/}" "$target/$(basename "$skill")"
done
```

## Skills

| Skill | Covers |
|---|---|
| `data-engineering` | Orchestrator — routes a cross-domain task to the relevant skill(s) below, prunes what comes back by cost of reversal, and synthesizes; reads the standard the project already follows first, delivers inside it, and keeps improvements as separate proposals; also the entry point for judging whether a design is larger than its requirements justify |
| `python-data-engineering` | Gates for ingestion code: build vs buy before an extractor for a new source system, full reload vs watermark for each table, watermark state that outlives the run, stopping at startup when a renamed pipeline finds no watermark, and a timeout on every HTTP request added |
| `spark-data-engineering` | Gates for Spark jobs: whether the input needs a cluster at all before another Spark job is written, and Adaptive Query Execution's skew-join handling before a join is salted by hand |
| `project-structure-data-engineering` | Gate for a data job's `pyproject.toml`: `requires-python` bounded to the minor version the deployment runtime ships |
| `quality-data-engineering` | Gates for bad rows and shared schemas: rejected rows go to a quarantine destination and the run fails or alerts above a stated tolerance; rules for changing a shared event or table name the check that blocks an incompatible change |
| `researching-data-tools` | Checks versions, defaults, limits, prices and compatibility at the source that owns the fact, and answers with links and a list of what could not be verified. Based on the [`research` skill](https://github.com/mattpocock/skills/tree/main/skills/engineering/research) by Matt Pocock (MIT) |

There are no reference skills for SQL, modeling, orchestration, streaming or cloud infrastructure: the five that existed were retired after 217 cases, covering everything the suite had removed, found no wrong decision without them. See `docs/` for the design specs. The cases behind each gate, and the probes that found nothing to fix (including analytics and AI work), are recorded in `tests/baseline/`.

Every gate skill's identifier ends in the `-data-engineering` suffix, leading with its domain word (the orchestrator is just `data-engineering`), so none of them collide with unrelated `python`/`sql`/etc. skills you may already have installed elsewhere — `~/.claude/skills/` and `~/.agents/skills/` are flat, shared namespaces. The plugin itself is named `dataforge` — kept distinct from the orchestrator's `data-engineering` so a marketplace install never doubles up as `dataforge:data-engineering` colliding with anything.

## Updating

- **Plugin:** `claude plugin marketplace update dataforge`, then `claude plugin update dataforge@dataforge`.
- **Symlinks:** `git pull` in the clone. If a skill was added or removed, run the loop again and delete the links that no longer resolve.
