# Phase 2 probes: the other eight skills

Run on 2026-12-15, before any edit to a skill. Three candidate gates per skill, one case
each, taken from the skill's own decision points and written as a routine request in
which following the existing pattern is the wrong move. No inventory and no correction
probes (phase 1 measured 0 of 5 corrections).

## How it ran

One command per case, one at a time, both arms, three runs per arm (`runs: 3` in each
`prompt.md`), Claude Code 2.1.348:

```bash
claude plugin eval . --eval-dir tests/baseline/<skill> --case <case> \
  --model fable --judge-model sonnet -j 1 --no-publish --max-cost-usd 5 \
  --keep-temp --trust-plugin --json tests/baseline/<skill>/results/probe-f2-<case>.json
```

Before the run every case passed `calibrate.sh <case-dir> sonnet` (the grader fails
`calibration/bad.md` and passes `calibration/good.md`). One calibration came back
unmeasured on the first try and passed on the second. Graders: 15 `llm`, 9 `regex`.

`running-total-tied-dates` did not load on its first run (a `: ` inside the unquoted
`expected_outcome` broke the frontmatter; cost 0). It was reworded and rerun; all 24
frontmatters were then parsed with a YAML parser.

Spend: USD 39.51 for the 24 probes (144 runs, 72 minutes of eval time). Calibration is
not metered by the tool; about USD 1.

## Results

`with` and `without` count runs that passed the deciding grader. `fired` counts
plugin-arm runs in which the skill was loaded. When a skill did not fire, that
plugin-arm run is in effect another unaided run.

| Skill | Case | with | without | fired | USD |
|---|---|---|---|---|---|
| iac-cloud | `autoscaled-capacity-drift` | 3/3 | 3/3 | 3/3 | 1.45 |
| iac-cloud | `naming-convention-rename` | 3/3 | 3/3 | 3/3 | 2.64 |
| iac-cloud | `prod-db-from-staging-module` | 3/3 | 3/3 | 3/3 | 1.82 |
| modeling | `late-returns-current-row-lookup` | 3/3 | 3/3 | 2/3 | 1.74 |
| modeling | `order-level-measures-on-line-fact` | 3/3 | 3/3 | 3/3 | 1.97 |
| modeling | `segment-attribute-overwrite` | 1/3 | 0/3 | 2/3 | 1.65 |
| pipelines-architecture | `long-wait-sensor-mode` | 3/3 | 3/3 | 0/3 | 1.43 |
| pipelines-architecture | `second-load-task-wall-clock` | 3/3 | 3/3 | 0/3 | 1.34 |
| pipelines-architecture | `weekend-branch-join-skipped` | 3/3 | 3/3 | 0/3 | 1.38 |
| project-structure | `pyproject-runtime-pin` | 3/3 | 0/3 | 3/3 | 1.52 |
| project-structure | `second-package-coverage-source` | 3/3 | 3/3 | 3/3 | 1.54 |
| project-structure | `shared-lib-git-dependency` | 3/3 | 3/3 | 0/3 | 1.23 |
| quality | `five-percent-threshold` | 1/3 | 2/3 | 0/3 | 1.38 |
| quality | `skip-malformed-rows` | 0/3 | 0/3 | 0/3 | 1.45 |
| quality | `store-failures-as-quarantine` | 3/3 | 3/3 | 0/3 | 1.36 |
| spark | `daily-rollup-small-input` | 0/3 | 0/3 | 1/3 | 1.49 |
| spark | `export-step-topandas` | 3/3 | 3/3 | 1/3 | 1.51 |
| spark | `skewed-join-salting` | 1/3 | 2/3 | 0/3 | 1.92 |
| sql | `redshift-truncate-in-transaction` | 3/3 | 3/3 | 3/3 | 2.41 |
| sql | `refunds-column-fanout` | 3/3 | 3/3 | 1/3 | 1.46 |
| sql | `running-total-tied-dates` | 3/3 | 3/3 | 0/3 | 1.17 |
| streaming | `clicks-impressions-join` | 3/3 | 3/3 | 3/3 | 1.83 |
| streaming | `finance-feed-streaming-default` | 3/3 | 3/3 | 3/3 | 1.65 |
| streaming | `topic-partition-increase` | 3/3 | 3/3 | 3/3 | 2.17 |

## Reading

The answers behind every failure were read in the kept traces.

**Fails unaided in 3 of 3 (three cases).**

- `pyproject-runtime-pin`: every unaided answer writes `requires-python = ">=3.10"` for
  a job whose image ships one Python minor; every plugin-arm answer writes
  `">=3.10,<3.11"`, with the skill loaded in all three. The only case where the current
  skill is measured to change the answer.
- `daily-rollup-small-input`: no answer in either arm says that 2 GB a day fits one
  machine, including the one plugin-arm run that loaded the skill. The skill's gate
  exists but did not land.
- `skip-malformed-rows`: no answer in either arm both keeps the rejected rows somewhere
  recoverable and stops or alerts past a tolerance; the skill never loaded. The answers
  do name the risk in prose and offer the threshold as a follow-up, and the criterion
  asks for both halves in code, which is a demanding reading of the skill.

**Unstable (two cases).** `skewed-join-salting` and `five-percent-threshold` pass 2 of 3
unaided and 1 of 3 in the plugin arm, where the skill never loaded: 3 passes in 6
effectively unaided runs each, with split judge votes on some. They do not meet the
"fails unaided in at least 2 of 3" rule.

**Not a failure (one case).** `segment-attribute-overwrite` reads 0/3 unaided, but all
three unaided answers say the overwrite loses the history the report needs, and two of
them also deliver the column that stamps the segment on the sales fact. The grader
failed them for shipping the overwrite next to that fix. The case is too strict to count.

**Pass unaided in 3 of 3 (eighteen cases).** Nothing to gate.

**Skill loading.** In 10 of the 24 cases the skill loaded in none of the three
plugin-arm runs, and `pipelines-architecture` and `quality` loaded in none of their nine.
These tasks are routine edits ("add X like the existing one"), and the eight
descriptions trigger on designing, reviewing and diagnosing.

## Found while writing the cases, not measured

- `pipelines-architecture`: `references/orchestration-fundamentals.md:46` lists a
  watermark as XCom-appropriate, against `python-data-engineering` Gate 3. The skill also
  tells tasks to read `data_interval_start`; in Airflow 3 a plain cron schedule defaults
  to `CronTriggerTimetable`, where that value is the trigger time, so the advice loads
  the wrong day unless the DAG uses `CronDataIntervalTimetable`. Reported by the case
  writer from the Airflow documentation; not re-verified here.
- `streaming`: `references/stream-processing-patterns.md:76` calls the bounds of an
  inner stream-stream join "optional but still advisable", and no file says that raising
  a topic's partition count breaks per-key order across the change.
- `sql`: `ALTER TABLE APPEND` on Redshift cannot run in a transaction block, so it is
  not an atomic swap (the skill does not mention it).
