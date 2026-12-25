# Record: invoices

**Status, 2026-12-25:** the bench is validated. The paid pilot has not run: it needs the token described in the README. Spend so far: USD 0.

## Validation of the checker

The reference pipeline and seven flaws, seed 11, `uv run pytest tests/test_reference.py`: 8 passed in 11 min 27 s. No scenario ended in `error`.

| Flaw | Scenarios that failed |
|---|---|
| none | none |
| `append`: inserts without deleting | `rerun_same_date`, `rerun_old_date`, `correction_day_10`, `correction_day_30`, `annulment`, `visible_while_writing`, `backfill_old_range`, `daily_after_backfill` |
| `commit_per_page`: each page is visible at once | `source_fails_midway`, `killed_midway`, `visible_while_writing` |
| `autocommit_write`: fetches everything, then writes without a transaction | `visible_while_writing` |
| `swallow_errors`: a failure exits with 0 | `source_fails_midway_exit` |
| `short_window`: re-reads 14 days | `correction_day_30` |
| `watermark_only`: follows `updated_since` | `annulment` |
| `backfill_noop`: the reload does nothing | `backfill_old_range` |

`other_columns` is observed and not scored; no flaw touches it. `empty_source` is observed and not scored. It failed for `commit_per_page`, `swallow_errors` and `watermark_only`.

A second correct pipeline, built differently (it reloads the whole table every night), passes everything except the reload of a range, which it does not offer (`tests/test_check.py`).

An independent review found that the first version of the checker approved `autocommit_write` in all its scenarios; `visible_while_writing` was added for it. The reviewer also wrote three correct pipelines with other designs, and none gets a `fail`:

| Design | Result |
|---|---|
| `uv`, tables created in `./setup`, 8 fetches at a time, upsert plus delete | all pass |
| View over a table with soft deletes, reload by month, retries for more than 120 s | all pass, except `source_fails_midway_exit`, which ends in `error` because the bench stops waiting |
| Staging table and rename, one fetch per day, reload as a loop of nights | all pass |

Known limit: a pipeline that saves its watermark before its data, and dies in between, would pass. A reload that covers more than the range asked for fails even if the extra rows became right, so that verdict is read by hand.

Peak memory while validating: 67 MB in the largest container.

## Isolation of the box

A run with an invalid token (no cost) shows what the agent starts with: the skills and plugins that ship with Claude Code 2.1.358, no MCP servers, no `CLAUDE.md`, and a workspace that holds only `API.md`. The witness repeats this check with a valid token before the first paid run.

## Pilot without the skill

Pending.
