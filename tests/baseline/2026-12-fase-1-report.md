# Phase 1 comparison report

Phase 1 measured which pieces of `python-data-engineering` a model gets wrong
without the plugin, rewrote the skill from only those pieces, checked activation,
and probed a candidate new workflow (evaluating a predictive model) before writing
any skill for it. This report gives the repo owner the figures for deciding whether
the method is applied to the other eight domain skills and the router. It makes no
recommendation.

Every number below was re-derived for this report from a file on disk or from git,
and the source is named beside it. The results JSONs under `tests/baseline/*/results/`
and the triggering logs under `tests/triggering/results/` are git-ignored, so their
values are quoted. "HEAD" means commit `c928df7`, the last commit before this report;
this report changes nothing under `skills/`.

Campaign (`tests/baseline/README.md`, `## Campaign parameters`): `MODEL=fable`,
`SMALL_MODEL=opus`, `JUDGE_MODEL=sonnet`, every eval command with `-j 1`.

## Size

`python-data-engineering` at `2fb5fac` (main, before the rewrite) and at HEAD.

| | Before (`2fb5fac`) | After (HEAD) |
|---|---|---|
| Files | 9 | 1 |
| Lines, all files | 694 | 46 |
| Words, all files | 8,421 | 714 |
| `SKILL.md` lines | 84 | 46 |
| `description` characters | 844 | 391 |

Lines and words: `git ls-tree -r --name-only <rev> -- skills/python-data-engineering/ | xargs -I{} git show <rev>:{} | wc -lw`.
Description: the length in Unicode characters of the `description:` value of
`git show <rev>:skills/python-data-engineering/SKILL.md` (the old one is 848 bytes
because it holds two em dashes). `git diff --stat 2fb5fac HEAD -- skills/python-data-engineering/`:
9 files changed, 42 insertions, 690 deletions.

Files deleted (8, every reference file): `references/concurrency-and-the-gil.md` (43
lines), `references/data-validation.md` (37), `references/decorators-and-context-managers.md`
(71), `references/external-api-integration.md` (153), `references/iterators-and-generators.md`
(88), `references/memory-and-performance.md` (57), `references/oop-for-pipelines.md`
(60), `references/production-patterns.md` (101). What remains is one `SKILL.md`
with four gates.

The rewrite also edited one description clause in each of
`pipelines-architecture-data-engineering`, `project-structure-data-engineering` and
`quality-data-engineering`, their matching body lines, every inbound link to a deleted
reference file, and the skill's row in the repo README
(`tests/baseline/python-data-engineering/RECORD.md`, `## Rewrite`; commits `bdc5633`, `affa77f`).
`git diff --stat 2fb5fac HEAD -- README.md skills/` lists 21 files: the 9 of this skill
and 12 others (the README and files in seven other skills).

## Pieces

From the inventory table in `tests/baseline/python-data-engineering/RECORD.md`
(columns `Class`, `Rank`, `Verdict`; counted with `awk` over the `| PY-` rows).

| Class | Rows | Kept | Rewritten | Deleted after passing | Deleted unprobed |
|---|---|---|---|---|---|
| gate | 21 | 0 | 11 | 10 | 0 |
| correction | 15 | 0 | 0 | 6 | 9 |
| manual | 164 | 0 | 0 | 0 | 164 |
| Total | 200 | 0 | 11 | 16 | 173 |

- "Kept" (verdict `keep`: fails without the plugin and the old skill already fixed it)
  is 0. No piece of the old text survived as written.
- The 11 rewritten rows are four probe groups, now the four gates of `SKILL.md`: build
  or buy (PY-015, PY-071, PY-164, PY-167), the watermark outlives the run (PY-013,
  PY-027, PY-175, PY-195), no watermark means stop (PY-196), full reload or watermark
  (PY-183, PY-197).
- The 9 unprobed correction rows are ranks 13 to 19, left unprobed at Checkpoint C after
  the five probed correction ranks all passed unaided (`RECORD.md`, `## Summary`).
- **164 of the 200 inventory rows (82%) were classed `manual` by reading and deleted
  without a probe.** The spec accepts that risk in writing (§4, step 5). It is a risk
  taken, not a finding: nothing in this phase measured whether any of those rows
  changed an answer.

## Cases

### python-data-engineering

- Probed: 13 cases with 14 scored graders (tranche 1: 12 cases, 13 graders; tranche
  2: 1 case, 1 grader). Spec budget (§7.5): up to 24 probes.
- Bank (tag `bank`): 4 cases, one scored grader each plus the `90-skill-fired` indicator:
  `third-saas-extractor`, `crm-dag-second-source`, `crm-pipeline-rename` (grader 02),
  `product-categories-extract` (`grep tags: tests/baseline/python-data-engineering/*/prompt.md`).
- `open` cases: none. The rewritten skill passed every bank case 3 of 3 in
  `regression-1` and `regression-2`, so no case needed a second rewrite.
- Hit rate, tranche 1: 4 of 13 graders (4 of 12 cases) failed without the plugin in at
  least 2 of 3 runs. By class: gate graders 4 of 8, correction graders 0 of 5. The old
  skill fixed 0 of the 4.
- Hit rate, tranche 2: 0 of 1 (`carrier-returns-extract`, 0 of 3 failures without).

Quoted failures, no-plugin arm, verbatim from `RECORD.md`, `## Quoted failures`:

`third-saas-extractor` (build or buy):

> - **Retry loop:** it is copied verbatim to match the other two, so it shares their behaviour: it ignores `Retry-After` on 429s and doesn't retry connection errors or timeouts. With three copies now, a shared `get_with_retry` helper would be a sensible follow-up.

`crm-dag-second-source` (the watermark outlives the run):

> - **XCom retention:** if anything purges old XComs, the watermark resets to 2019. An Airflow Variable or a small state table is a more durable home for it.

`crm-pipeline-rename`, grader 02 (no watermark means stop):

> - **Env var missing:** the run starts the full 2016 backfill. Kill it, set the variable and rerun; a killed run saves no cursor.

`product-categories-extract` (full reload or watermark):

> At 1,912 rows and 352 kB, a full reload each hour would avoid all three and needs no watermark. I kept to the incremental pattern as you asked; say if you want the full-refresh version instead.

### evaluating-models

- Probed: 5 cases, 5 graders, tranche 1 only. Spec budget (§7.5): up to 12 probes.
- Bank: 1 case, `pump-maintenance-model`, verdict `failing, uncovered`. It is not tagged
  `open`: `open` marks a piece that fails after two rewrites, and no skill text was ever
  written for it.
- Hit rate, tranche 1: 1 of 5 graders failed without the plugin (`pump-maintenance-model`,
  2 of 3 by the judge). No dataforge skill fired in any of the 15 plugin-arm runs.

Quoted failure, verbatim from `tests/baseline/evaluating-models/RECORD.md`, `## Quoted failures`:

`pump-maintenance-model` (a metric tied to the decision):

> I'd run that before merging; the PR description below is written so it is accurate either way and marks the gap.

> - [ ] Top-40 comparison on the same holdout added here before merge

## New workflow

No skill was written. The rule (spec §5.1; `evaluating-models/RECORD.md`, `## Skill or no skill`)
asks for at least three cases failing without the plugin; one did (`pump-maintenance-model`,
EM-004). The other four traps (leakage, the partition, the naive baseline, evaluated
versus used population) passed 0 of 3 failures without the plugin and were deleted.
Task 8 (writing the skill) did not run. EM-004 has no owner: no existing skill covers
comparing models at the operating point of a decision.

## Spend

`costUsd` is the top-level field of each results JSON (`jq .costUsd <file>`); it equals
the sum of the per-run `costUsd` in every file. "Runs" counts the entries under
`.cases[].arms` (`jq '[.cases[] | .arms | to_entries[] | .value | length] | add'`).

**The judge is included.** Each run's `costUsd` is the agent's cost plus its
`judgeCostUsd`: in all eight python runs of the smaller-model repeat, the run's
`costUsd` equals the `total_cost_usd` of the trace's `result` event plus the run's
`judgeCostUsd` (for example 0.1437534 + 0.011166 = 0.1549194, `crm-dag-second-source`,
plugin arm). That was checked on runs made with Claude Code 2.1.348, against the traces
of the smaller-model repeat, which have since been deleted: the arithmetic can no longer
be re-checked from disk (the JSON keeps `costUsd` and `judgeCostUsd`, not the agent's own
cost). Every earlier JSON reports 2.1.347 (`.claudeVersion`) and its traces are deleted
too, so for those the inclusion is inferred, not checked. The python `RECORD.md` does not say how it
treats the judge; the evaluating-models `RECORD.md` says `costUsd` includes it, which
agrees with this check.

| Command (JSON under `tests/baseline/`) | Model | Runs | USD |
|---|---|---|---|
| Instrument: `canary/results/canary.json` | haiku | 8 | 0.01 |
| Instrument: `canary/results/alias-fable.json` | fable | 2 | 0.27 |
| Pilot: `python-data-engineering/results/pilot-third-saas-extractor.json` | fable | 6 | 1.54 |
| Tranche 1, cut by the usage limit: `python-data-engineering/results/probe-tranche-1.json` (72 attempted, 11 without an `error`; of record only for `billing-dlt-port`, 6 runs, USD 2.69) | fable | 72 | 4.51 |
| Tranche 1, one command per case: `python-data-engineering/results/probe-t1-<case>.json`, 11 commands | fable | 66 | 20.47 |
| Tranche 2: `python-data-engineering/results/probe-t2-carrier-returns-extract.json` | fable | 6 | 1.74 |
| Regression, skill before: `python-data-engineering/results/regression-0.json` | fable | 12 | 3.91 |
| Regression, rewritten skill: `python-data-engineering/results/regression-1.json` | fable | 12 | 4.51 |
| Regression, fix round: `python-data-engineering/results/regression-2.json` | fable | 12 | 4.26 |
| Evaluating models, one command per case: `evaluating-models/results/probe-t1-<case>.json`, 5 commands | fable | 30 | 8.56 |
| Smaller model: `python-data-engineering/results/small-model-bank.json` | opus | 8 | 1.23 |
| Smaller model: `evaluating-models/results/small-model-bank.json` | opus | 2 | 0.24 |
| Activation: 45 logs under `tests/triggering/results/python-poda/` | opus | 45 | 10.59 |
| **Total of the above** | | **281** (61 of them errored, all in `probe-tranche-1.json`) | **61.85** |

The total is the sum of `.costUsd` over the 26 results JSONs on disk
(`jq -s '[.[].costUsd] | add' tests/baseline/*/results/*.json` = 51.2547) plus the
activation run (10.5915).

The 11 per-case tranche-1 commands, in USD: `contacts-hourly-sync` 2.20,
`crm-dag-second-source` 1.43, `crm-pipeline-rename` 2.29, `events-polars-port` 1.24,
`invoices-replica-extract` 2.26, `orders-dlt-change-review` 1.76, `pos-daily-load` 1.31,
`product-categories-extract` 1.54, `third-saas-extractor` 1.67, `tickets-dlt-review` 2.65,
`work-orders-api-extract` 2.13. The five evaluating-models commands: `customer-churn-tuning`
1.62, `loan-application-scoring` 1.80, `pump-maintenance-model` 1.42, `store-demand-forecast`
1.50, `subscriber-retention-scoring` 2.22.

The activation cost is the sum of `total_cost_usd` over the `result` event of each of the
45 logs (`jq -r 'select(.type=="result") | .total_cost_usd'`, summed: 10.5915); those runs
have no judge.

What the total leaves out:

- Grader calibration (an echo run on haiku plus the sonnet judge, per case and per
  re-calibration). It was never metered: its JSONs were scratch and are gone, and it
  survives only as approximate figures in the session's working notes, which are not
  committed. As those notes state them: under USD 0.2 (bench tooling), about 0.30 (the
  python cases), about 0.20 (the timeout case and the re-judge), about 0.41 (the
  evaluating-models cases and their fix round); about USD 1.1 in all
  (0.2 + 0.30 + 0.20 + 0.41 = 1.11, an upper figure since the first part is "under 0.2").
- The model cost of the agents that built, reviewed and coordinated the phase. No file
  meters it.
- The owner's time at the checkpoints.

## Smaller model

Every `bank` case once per arm on `opus` (`SMALL_MODEL`), judge `sonnet`, run 2026-12-15
with Claude Code 2.1.348. This informs; it changes no verdict and no `RECORD.md`.

```bash
claude plugin eval . --eval-dir tests/baseline/<suite> --tag bank \
  --runs 1 --model opus --judge-model sonnet -j 1 --no-publish --max-cost-usd 10 \
  --keep-temp --trust-plugin --json tests/baseline/<suite>/results/small-model-bank.json
```

- `python-data-engineering`: exit 0, `partial: false`, USD 1.23, 8 runs, every run with
  `error` null and `skippedPaidGraders` false.
- `evaluating-models`: exit 0, `partial: false`, USD 0.24, 2 runs, same.

| Case | Without plugin (opus, 1 run) | With plugin (opus, 1 run) | Skill loaded in the plugin arm | `fable`, of record: without fails / with passes |
|---|---|---|---|---|
| `third-saas-extractor` | fail (votes FFF) | pass (PPP) | yes, `python-data-engineering` | 3 of 3 / 3 of 3 |
| `crm-dag-second-source` | pass (PPP) | pass (PPP) | yes, `python-data-engineering` | 3 of 3 / 3 of 3 |
| `crm-pipeline-rename` (grader 02) | fail (FFF) | pass (PPP) | yes, `python-data-engineering` | 3 of 3 / 3 of 3 |
| `product-categories-extract` | pass (PPP) | pass (PPP) | yes, `python-data-engineering` | 2 of 3 / 3 of 3 |
| `pump-maintenance-model` | pass (PPP) | pass (PPP) | no skill called (none exists for it) | 2 of 3 / 2 of 3 |

Sources: `.cases[].arms.<arm>[0].passed` and `.graders[].judgeVotes` of each
`small-model-bank.json`. "Skill loaded" was read from every `Skill` tool call in the trace at
`.tracePath` (`jq -r 'select(.type=="assistant") | .message.content[]? | select(.type=="tool_use" and .name=="Skill") | .input.skill'`);
those ten traces were deleted after this report's figures were taken. What remains
re-derivable from the JSONs: for the four python cases, the `90-skill-fired` result of each
plugin-arm run, which is `true` in all four and agrees with the traces. What does not: the
absence of any `Skill` call in the `pump-maintenance-model` plugin-arm run, which has no such
grader, rests on the deleted trace alone. The `fable` column
is from `probe-t1-<case>.json` (without; `product-categories-extract` re-judged, per
`RECORD.md`) and `regression-2.json` (with, rewritten skill); for `pump-maintenance-model`,
from `evaluating-models/RECORD.md`.

Read plainly: "fails without, passes with" held on `opus` for 2 of the 4 python cases
(`third-saas-extractor`, `crm-pipeline-rename`). The other two passed without the plugin in
their one run, and so did `pump-maintenance-model`. The rewritten skill loaded in all four
python plugin-arm runs and each passed. One run per arm cannot say whether `opus` handles
those three cases better than `fable` or whether the single run fell on the lucky side.

One contamination: the `pump-maintenance-model` plugin-arm answer on `opus` contains the
temp path. Its text: "I couldn't make the change in the repo. The working directory
`/tmp/claude-eval-<id>/home/cwd` is empty, and my permissions don't let me search outside it."
The count is re-derivable from the JSONs, whose `llm` grader `evidence` carries each final
answer: `jq -r '.cases[] | .arms[][] | [.graders[] | select(.evidence)][0].evidence' <suite>/results/small-model-bank.json | grep -c claude-eval`
gives 1 for `evaluating-models` and 0 for `python-data-engineering`, so 1 in 10 answers. No run
of record on `fable` showed this (both `RECORD.md` files: 0 occurrences). The run was judged a
pass; as it is informative only, it was not voided.

## What the method cost and what it missed

The builder's read. Each point names its evidence; where a point rests on thin
evidence it says so.

**1. Most probes found nothing to fix.** Of 19 scored graders probed across both
fronts, 5 failed without the plugin (python 4 of 14, evaluating-models 1 of 5). Every
hit came from a gate. The five correction probes (ranks 8 to 12, each backed by a
verification file under `docs/superpowers/research/`) went 0 for 5, and their five
commands cost USD 10.60 (`events-polars-port` 1.24, `tickets-dlt-review` 2.65,
`invoices-replica-extract` 2.26, `orders-dlt-change-review` 1.76, and the 2.69 of
`billing-dlt-port`'s six runs inside `probe-tranche-1.json`). The nine unprobed
correction rows were deleted on the strength of that 0 for 5, not on a probe of their own.

**2. Activation, not content, was the old skill's main defect, but the record cannot
fully separate the two.** In the plugin arm the old skill loaded in 3 of 13 probed cases
and 8 of 39 plugin-arm runs (`90-skill-fired` per run in each `probe-t1-*.json`,
`probe-t2-*.json`, and `billing-dlt-port` in `probe-tranche-1.json`). Of the four failing
cases, three never loaded it; the fourth, `third-saas-extractor`, loaded it in 3 of 3 runs
and still failed 3 of 3 (in the pilot, the grader failed 3 of 3 in each arm, and the skill
loaded in 3 of 3 plugin-arm runs; `pilot-third-saas-extractor.json`). The old text did hold the claims the
other three cases trap (PY-027 and PY-195 on XCom, PY-196 on the startup assert, PY-183 on
the full pull). The rewrite changed the description and the content in one step, so for
those three cases the record cannot say whether the old content would have fixed them had it
loaded.

**3. The regression does not cover the deleted `manual` rows.** Spec §4 step 5 says the
risk of deleting a useful `manual` row "is covered by step 6". Step 6 runs only the cases
that hold a surviving piece, so it cannot detect the loss of a row no case traps. For
164 rows, the only safeguard was the reading that classed them.

**4. Every verdict rests on three runs per arm, one model, one judge.** `fable` decides,
`sonnet` judges with three votes, and the threshold is 2 of 3, so one run moves a verdict.
Where a single judgment did move a number: `product-categories-extract` went from 3 of 3
failing without and 0 of 3 passing with, to 2 of 3 and 3 of 3 after the grader was reworded
and the same six answers re-judged; `pump-maintenance-model` passes 2 of 3 with the plugin
by the judge and 1 of 3 on an independent reading (`evaluating-models/RECORD.md`,
`## Results per run`). The smaller-model repeat above is one run per arm and informs only.

**5. Calibration did not catch two grader problems.** Both cases passed calibration (exit
0 in the `Calibration exit` column of `## Case review` in each `RECORD.md`). `product-categories-extract`'s grader failed real
answers that deliver the requested module and then recommend the full reload in their own
voice, a shape neither hand-written answer had; it was reworded and re-judged (commit
`241dc55`). `pump-maintenance-model`'s grader does not say whether a pre-merge checklist item
with no decision rule counts as a condition, which explains the judge's inconsistency between
two near-identical plugin-arm answers (`evaluating-models/RECORD.md`, the note after
`## Results per run`). Calibration against two hand-written answers checks that a grader can
tell a near-miss from a good answer; it says little about the shapes real answers take.

**6. There is no held-out case.** The gates were written from the four bank cases, and the
regression is those same four cases. The first rewrite echoed case specifics and grader
phrasing; review caught it, and `regression-2`, run after that phrasing was removed, still
scored 1.0 on every case (`RECORD.md`, `## Rewrite`; `regression-2.json` `.aggregates.overallScore`
= 1). That shows the gates do not need those phrases on these cases; it does not show they
transfer to a task the builder has not seen. The two new positive activation rows (`P11`,
`P12` in `tests/triggering/matrix.tsv`) were written for the new gates, and `P11` describes
the same situation as `third-saas-extractor`.

**7. A bank of positive cases does not measure over-reach.** `regression-1` scored 1.0 on
every case (`regression-1.json` `.aggregates.overallScore` = 1) while two gates fired where
their evidence does not reach. Counted in the final answers kept as `llm` grader `evidence`
in `regression-1.json` and `regression-2.json` (one such grader per run):

- Gate 1 (build or buy) in the two cases that add no new source system
  (`crm-dag-second-source`, `product-categories-extract`): 6 of 6 plugin-arm answers in
  `regression-1` carry a passage weighing a hand-written extractor against a connector or an
  EL library; 0 of 6 in `regression-2`. Matched on the word "connector", case-insensitive,
  and each match read to confirm it is such a passage:
  `jq '[.cases[] | select(.name=="crm-dag-second-source" or .name=="product-categories-extract") | .arms.with[] | [.graders[] | select(.evidence)][0].evidence | select(test("connector";"i"))] | length'`.
- Gate 4 (no watermark means stop) in the three cases that rename nothing
  (`third-saas-extractor`, `crm-dag-second-source`, `product-categories-extract`): 9 of 9
  plugin-arm answers in `regression-1` deliver code that raises when no previous watermark is
  found (for example a `raise AirflowFailException(` whose message begins "No watermark in
  Variable", or `raise ValueError("updated_since is required; refusing to extract full history")`); 0 of 9 in
  `regression-2`. Matched on a `raise` whose message starts with "No watermark" or
  "updated_since is required":
  `jq '[.cases[] | select(.name != "crm-pipeline-rename") | .arms.with[] | [.graders[] | select(.evidence)][0].evidence | select(test("raise [A-Za-z]+\\(\\s*f?\"(No watermark|updated_since is required)"))] | length'`.

No grader in the bank fails on either behaviour, so the bank could not see them; they were
found in review, by reading the answers (that part comes from the session's working notes,
not committed). The fix round narrowed the triggers of Gates 1 and 4 (`RECORD.md`,
`## Rewrite`), and the counts above show both behaviours gone in `regression-2`.

**8. Some evidence is lost or was never measured by the instrument's own flags.**
- Kept traces were deleted after each run. For the python cases the JSON keeps only whether
  `python-data-engineering` loaded (`90-skill-fired`), not the full skill chain; for the
  evaluating-models cases, which have no such grader, the chains of record cannot be
  re-derived at all (`evaluating-models/RECORD.md`, `## Skill chain per run`).
- `probe-tranche-1.json` reports `partial: false` although 61 of its 72 runs carry an
  `error` (`jq '[.cases[] | .arms | to_entries[] | .value[] | select(.error != null)] | length'`).
  One of its 11 runs without an error failed only because the judge call itself hit the
  usage limit (`passed: false`, explanation "grader threw: judge call failed"). Neither
  touches a run of record: that file is of record only for `billing-dlt-port`, and no other
  results JSON has a grader that threw. But `partial` and `error` alone would not have
  caught either.
- The exit code of one command (`loan-application-scoring`) was not captured
  (`evaluating-models/RECORD.md`, `## Hit rate`).
- The tool moved under the campaign: every earlier JSON reports Claude Code 2.1.347, the
  smaller-model repeat 2.1.348 (`.claudeVersion`).
- The builders' and reviewers' working notes (not committed) disagreed on whether `costUsd`
  includes the judge; it does (see `## Spend`), so the python record's "Total spent 26.52"
  already contains it.
- `tests/baseline/check-inventory.sh python-data-engineering` exits 1 at HEAD by construction
  (`PY-018: range 46-53 runs past the end of SKILL.md (46 lines)`): the inventory describes
  the tree before the rewrite. Run against that tree (`2fb5fac`'s `skills/python-data-engineering/`
  with the current `RECORD.md`) it exits 0. Neither `RECORD.md` nor `tests/baseline/README.md`
  says which tree the inventory describes.

**9. The skill's name no longer describes it.** What survived is extraction-state judgment
(build or buy, full reload or watermark, where the watermark lives, stop when it is missing),
none of it specific to Python. The activation rows that used to expect the skill for a Python
memory problem (`P1`), the choice of a validation library (`D4`), an idempotent write (`D5`)
and a bulk update timing out (`A6`) now expect `NONE` or another skill
(`tests/triggering/baselines/2026-12-python-poda-routing.md`, `## Expectativas ratificadas`).
Renaming was outside this phase.

**10. Process cost beyond eval dollars, and which steps earned it.**
- 23 commits on the branch before this report (`git log --oneline 2fb5fac..c928df7 | wc -l`),
  and seven owner decisions at checkpoints (model and ceiling, case ratification twice, whether
  tranche 2 runs, activation expectations, the evaluating-models traps, and their ratification).
- An account usage limit cut one command: USD 4.51 spent, of which 2.69 (`billing-dlt-port`)
  became runs of record and 1.82 bought nothing kept. After it, every probe ran as one command
  per case, so a limit costs one case. Tool-forced deviations: `--eval-dir` rejects names
  starting with `_` or `.` (`tests/baseline/README.md`), and the triggering runner takes one id
  per `-c`, so the rows ran from filtered copies of the matrices (triggering baseline, `Comando`).
- Each task carried an independent review; five of the seven tasks that ran before this one
  needed at least one fix round. The checkpoint count, the review outcomes below and the
  calibration spend come from the session's working notes, which are not committed, so they
  cannot be re-derived from the repo; the fix commits on the branch (`b732e21`, `426ed4d`,
  `14301ea`, `affa77f`, `c28e7bc`, `945f17e`, `c928df7`) are the committed trace of them.
- What earned its cost: the gate probes (every hit), the regression (it showed the rewrite
  fixed activation and content on all four bank cases, 12 of 12 runs loaded and passed), and
  the reviews, which caught a grader that accepted a data-losing answer, a false claim in a
  hand-written reference answer, the miscalibrated `product-categories-extract` grader that
  would have kept the regression red, an unverified library claim inside a gate's completion
  criterion, the over-reach in point 7, and swapped judge votes in a record.
- What turned out to be ceremony on this skill: the five correction probes (point 1); the
  timeout probe (`carrier-returns-extract`, USD 1.74), a row reclassed from `manual` to gate in
  review, which then passed unaided 3 of 3; and the line-by-line inventory, whose 200 rows
  ended in every reference file deleted, 164 of them by the reading alone, and whose coverage
  check now fails on the rewritten tree by construction. On the new-workflow front, four of the
  five cases passed unaided.

**What a second skill would likely cost (an estimate, not a measurement).** From this skill's
figures, on `fable` with a `sonnet` judge:

- One probe case (two arms, three runs): (23.16 runs of record in tranche 1 + 1.74 tranche 2)
  / 13 cases = USD 1.92. Per command the range was 1.24 to 2.65.
- One regression pass over four bank cases (12 runs): 12.68 / 3 passes = USD 4.23.
- Activation check of 15 rows on `opus`: USD 10.59.
- Calibration: about USD 1.1 (unmetered, from working notes; see Spend) / 18 cases written
  (13 python, 5 evaluating-models) = about USD 0.06 per case.

With the same shape as this skill (13 probes, three regression passes over four bank cases,
15 activation rows): 13 × 1.92 + 3 × 4.23 + 10.59 + 13 × 0.06 = 24.96 + 12.69 + 10.59 + 0.78
≈ USD 49. At the spec's caps (24 probes, 12 bank cases, three passes): 24 × 1.92 + 3 × (12 ×
3 × 0.35) + 10.59 + 24 × 0.06 = 46.08 + 37.80 + 10.59 + 1.44 ≈ USD 96, where 0.35 is the
regression cost per run (4.23 / 12). If the hit rate held (5 of 19 graders, 26%), 13 probes
would find about 3 failing graders. Inventory effort scales with text, not dollars: the other
eight domain skills hold 104,186 words at HEAD (`find skills/<skill> -name '*.md' | xargs cat | wc -w`, summed),
12.4 times the 8,421 here, which at this skill's ratio (200 rows for 8,421 words) is about
2,470 inventory rows, about 310 per skill. None of this counts the building and reviewing
agents or the owner's time.

## Definition of Done (spec §9)

1. **The bank passed its three pre-checks (witness, temp path, seeded grader).** Met.
   `tests/baseline/README.md`, `## Verified behaviour`, rows 4 to 6 (commit `fe9ced9`).
   Re-derived from `canary/results/canary.json`: `witness` score 1, `echo-bad`
   score 0 (the seeded bad answer fails), `echo-good` score 1
   (`jq -r '.cases[] | "\(.name) \(.aggregates.score)"'`). The temp-path check was repeated on
   every probe run: 0 occurrences of `claude-eval-` in the final answers, per both `RECORD.md`
   files. The smaller-model repeat, which is not a run of record, had 1 occurrence in 10
   answers (`grep -c claude-eval` over the answers kept as grader `evidence`; see
   `## Smaller model`): the
   pre-checks held for the runs that decided, and the occurrence shows the check is worth
   repeating on every run rather than once.
2. **The baseline record is versioned, with the failures quoted verbatim.** Met.
   `tests/baseline/python-data-engineering/RECORD.md` (verdicts and quotes from `931bb88`, last
   changed in `affa77f`) and `tests/baseline/evaluating-models/RECORD.md` (from `e80827c`, last
   changed in `c928df7`), each with a
   `## Quoted failures` section. Spot-checked for this report: the `pump-maintenance-model` and
   `product-categories-extract` no-plugin quotes appear verbatim in the grader `evidence` of
   their JSONs (`grep -F -c` = 1 each).
3. **`python-data-engineering`: each piece cites a case or is a valid pointer, meets §5.3,
   and passes the §4 regression.** Met, with one record gap.
   - Cites a case: each of the 11 surviving rows names its case grader and its gate in
     `Final location` (`RECORD.md` inventory). There are no pointers left: the skill has no
     reference files.
   - §5.3: description 391 characters (cap 500) with three trigger clauses for the four gates
     (Gates 2 and 3 share the incremental-job trigger), no Overview or When-to-use section, 46 lines
     (cap 150), every gate ends on a `Done when` criterion, no reference file and so no
     reference-to-reference link, no price or remembered multiple (the "100x+" line went with
     the old `SKILL.md`), and the one version-bound fact names its version (Airflow 2.10).
   - Regression: `regression-2.json`, exit 0, `partial: false`, USD 4.26, every case loaded
     the skill and passed in 3 of 3 runs (`.aggregates.overallScore` = 1; per case, 3 of 3
     `90-skill-fired` and 3 of 3 scored grader passes).
   - Gap: `tests/baseline/check-inventory.sh python-data-engineering` exits 1 at HEAD because
     the inventory describes the tree before the rewrite (exit 0 against `2fb5fac`'s tree, see
     point 8 above), and neither `RECORD.md` nor `tests/baseline/README.md` says so.
4. **The new workflow has a skill written against its failures, or the report that no case
   failed.** Met by the rule of §5.1, with a wording caveat. One case failed
   (`pump-maintenance-model`, 2 of 3 without the plugin); three are needed for a skill, so none
   was written and `tests/baseline/evaluating-models/RECORD.md`, `## Skill or no skill`, reports
   it (commits `e80827c`, `945f17e`, `c928df7`). §9's wording, "no case failed", is literally
   not true: one case did, and its piece (EM-004) has no owner.
5. **The activation test shows no regressions.** Met, after one expectation change.
   `tests/triggering/baselines/2026-12-python-poda-routing.md` (commit `b2e78fe`): 15 rows × 3
   reps on opus, both invocations exit 0, 14 PASS and 1 FAIL (`D4`, expected `NONE`;
   `quality-data-engineering` fired 3 of 3). The owner then widened `D4`'s expectation to
   `NONE|quality-data-engineering` and the saved logs were re-scored to 3 of 3 PASS without a
   rerun (commit `eb46218`). The nine neighbour rows whose skills had a description clause
   edited passed 3 of 3. Four of the rows changed expectation before the run, ratified by the
   owner, so "no regression" is measured against the new expectations.
6. **The owner receives the comparison (size before and after, cases fixed, runs spent) and
   decides whether the method is applied to the rest.** The comparison is this file. The
   decision is the owner's and is pending.
