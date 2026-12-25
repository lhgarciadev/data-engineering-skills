# Pipeline bench

Asks an agent to build a data pipeline, then runs what it delivered against a simulated source and compares the warehouse with what the source knows to be true. Nothing here ships with the plugin.

Design: `docs/superpowers/specs/2026-12-25-pipeline-end-to-end-design.md`.

## Layout

| Path | What it is |
|---|---|
| `bench/limits.py` | CPU, memory, disk and swap limits |
| `bench/stack.py` | Starts and removes the containers |
| `bench/generate.py` | Runs the agent in the box, within a budget |
| `toolbox/Dockerfile` | The box: Python 3.12, `uv`, Node 22, `psql`, Claude Code |
| `cases/<case>/prompt.md`, `API.md` | All the agent sees |
| `cases/<case>/check.py` | Scenarios and verdicts |
| `cases/<case>/reference/` | A correct pipeline with switchable flaws, to test the checker |
| `cases/<case>/RECORD.md` | Results and spend |

## Limits

- One run at a time. All containers of a run add up to 4 CPU and 4 GB.
- It does not start with less than 6 GB of memory available or 20 GB of disk free.
- Docker ignores `--memory-swap` when `dockerd` runs without systemd, as it often does in WSL. The bench reads each container's swap and stops the box above 256 MB. That result is reported as `out_of_memory`, never as a failure of the pipeline.
- Everything carries the label `dataforge-bench=1`. If a run was killed and left something behind: `uv run python -m bench.stack clean`.

## Use

```bash
cd tests/pipeline-bench
uv run pytest -q                    # tests of the bench itself, no paid calls, about 11 minutes
uv run python -m cases.invoices.check <workspace> --adapter <adapter.json>
```
