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
| `cases/standard/` | A repository with its own standard (Airflow, dbt, Snowflake, data mesh, Data Vault), two requests and a reading rubric. Nothing is executed here: it is judged by reading the change |

## Limits

- One run at a time. All containers of a run add up to 4 CPU and 4 GB.
- It does not start with less than 6 GB of memory available or 20 GB of disk free.
- Docker ignores `--memory-swap` when `dockerd` runs without systemd, as it often does in WSL. The bench reads each container's swap and stops the box above 256 MB. That result is reported as `out_of_memory`, never as a failure of the pipeline.
- Everything carries the label `dataforge-bench=1`. If a run was killed and left something behind: `uv run python -m bench.stack clean`.

## Use

```bash
cd tests/pipeline-bench
uv run pytest -q                    # tests of the bench itself, no paid calls, about 15 minutes
uv run python -m cases.invoices.check <workspace> --adapter <adapter.json>
```

Paid runs need a token of their own. The agent can read it, so do not reuse your login, and revoke it when the pilot ends:

```bash
claude setup-token                  # in another terminal
mkdir -p ~/.config/dataforge-bench
# write CLAUDE_CODE_OAUTH_TOKEN=<token> in ~/.config/dataforge-bench/env, then:
chmod 600 ~/.config/dataforge-bench/env

uv run python -m bench.generate invoices --witness                      # up to USD 0.50
uv run python -m bench.generate invoices --run-id base-1 --max-usd 4.80
uv run python -m bench.generate standard --variant implicit --request targets --with-skill --run-id tgt-1 --max-usd 1.60
```

`--variant written` adds `docs/standards.md` to the repository, `implicit` leaves the code as the only evidence. `--with-skill` mounts this plugin from the working tree.

Deliveries, traces and spend are kept in `~/.cache/dataforge-bench/`. The bench refuses a run that could take the total over USD 15. A run ends as `complete`, `timeout`, `budget` or `error`; only `complete` says something about the agent.

After each run, copy the reload command from the delivered `OPERATIONS.md` into an `adapter.json`, before looking at any result, and use null when there is none:

```json
{"backfill": "./run --from {from} --to {to}"}
```
