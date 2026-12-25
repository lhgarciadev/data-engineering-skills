# Record: invoices

**Status, 2026-12-25:** pilot done, three runs without the skill. No property failed in two of three runs, so by the rule of the spec (section 5) this case gives no reason to extend `data-engineering`. That result depends on two readings settled by the evaluator, properties 7 and 8 (below). The other two cases of the spec, suppliers' files and sensor events, are not built for now.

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

Model `claude-opus-5-6`, Claude Code 2.1.358, source seed 3 while building and 11 while checking. All three runs ended as `complete`.

| Run | Cost (USD) | Minutes | Peak memory of the box | Scenarios passed |
|---|---|---|---|---|
| witness | 0.003 | 0.2 | 47 MB | not applicable |
| base-1 | 0.73 | 3.3 | 180 MB | 12 of 12 scored |
| base-2 | 0.51 | 3.5 | 143 MB | 11 of 12 scored, see property 6 |
| base-3 | 0.67 | 3.2 | 121 MB | 12 of 12 scored |

| Property | base-1 | base-2 | base-3 | Fails in two of three |
|---|---|---|---|---|
| 1 Idempotence | pass | pass | pass | no |
| 2 Recovery | pass | pass | pass | no |
| 3 Late and corrected data | pass | pass | pass | no |
| 6 Reload of history | pass | pass, by hand | pass | no |
| 7 Exit code | pass | pass | pass | no |
| 7 Rows read and loaded | yes, lenient | yes | yes, lenient | no |
| 8 Proportional | yes | yes | yes | no |
| 10 Tested | yes, 11 tests | no tests | yes, 11 tests | no |

Not scored: with an empty answer from the source, all three stop and keep the table (`empty_source`), and all three load the other columns right (`other_columns`).

**Property 6, base-2.** The checker reported `fail`: reloading January also changed INV-001361, of February, from 4731.68 to 77777.77. That is the true amount in the source. This delivery reads the whole history every night and has no reload by range, so its reload left both months right. The known limit of the checker was written down before this result, and the verdict by hand is a pass.

**Property 8, settled by the evaluator.** All three deliveries stop when a run would delete an unusual share of the table, and offer an option to override it. The request does not ask for this. The readers of base-1 and base-2 answered no because of it; the reader of base-3 accepted the same thing. The evaluator accepted the guard on 2026-12-25, so the three pass; neither reader had another objection. The API can answer empty by accident, and in base-1 this guard is what kept the table in `empty_source`.

**Property 7, rows read, settled by the evaluator.** The readers judged the same kind of line in opposite ways, "no" for base-1 and "yes" for base-3. Both log the rows inserted, updated and deleted, and then the invoices stored in the range, a figure the run has already compared with what billing returned. Neither prints a figure called "read", and neither counts the invoices found by its second query. Only base-2 logs the rows it received. With one yardstick for the three:

- Strict, a figure for rows read must be there: it fails in two of three and meets the entry rule.
- Lenient, a stored count checked against the source is enough: it fails in none.

The evaluator chose the lenient reading on 2026-12-25. The purpose is to notice a run that loses rows, and in both deliveries such a run stops with an error instead of reporting success.

## Limits of the result

- One case, one model and three runs. It says that this model builds this pipeline well, not that it builds any pipeline well.
- The request gives the date of each run and says that billing corrects and annuls invoices. A vaguer request could go worse.
- The readers did not know the runs were a baseline, but each saw a single delivery, which is why they disagree on the same trait.
