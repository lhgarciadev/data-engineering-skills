# Record: invoices

**Status, 2026-12-25:** the bench is validated. The paid pilot has not run: it needs the token described in the README. Spend so far: USD 0.

## Validation of the checker

The reference pipeline and six flaws, seed 11, `uv run pytest tests/test_reference.py`: 7 passed in 8 min 52 s. No scenario ended in `error`.

| Flaw | Scenarios that failed |
|---|---|
| none | none |
| `append`: inserts without deleting | `rerun_same_date`, `rerun_old_date`, `correction_day_10`, `correction_day_30`, `annulment`, `backfill_old_range`, `daily_after_backfill` |
| `commit_per_page`: each page is visible at once | `source_fails_midway`, `killed_midway` |
| `swallow_errors`: a failure exits with 0 | `source_fails_midway_exit` |
| `short_window`: re-reads 14 days | `correction_day_30` |
| `watermark_only`: follows `updated_since` | `annulment` |
| `backfill_noop`: the reload does nothing | `backfill_old_range` |

`empty_source` is observed and not scored. It failed for `commit_per_page`, `swallow_errors` and `watermark_only`.

A second correct pipeline, built differently (it reloads the whole table every night), passes everything except the reload of a range, which it does not offer (`tests/test_check.py`).

Peak memory while validating: 67 MB in the largest container.

## Isolation of the box

A run with an invalid token (no cost) shows what the agent starts with: the skills and plugins that ship with Claude Code 2.1.358, no MCP servers, no `CLAUDE.md`, and a workspace that holds only `API.md`. The witness repeats this check with a valid token before the first paid run.

## Pilot without the skill

Pending.
