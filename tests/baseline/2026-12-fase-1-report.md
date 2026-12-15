# Phase 1 comparison report

Phase 1 measured which pieces of `python-data-engineering` a model gets wrong
without the plugin, rewrote the skill from only those pieces, checked activation,
and probed a candidate new workflow (evaluating a predictive model) before writing
any skill for it. This report gives the repo owner the figures for deciding whether
the method is applied to the other eight domain skills and the router. It makes no
recommendation.

A closing pass run after this report changed the skill (a fifth gate, three corrected
sentences); the last section, `## Closing pass`, says what changed. Everything in between
describes the tree before it.

Every number below was re-derived for this report from a file on disk or from git,
and the source is named beside it. The results JSONs under `tests/baseline/*/results/`
and the triggering logs under `tests/triggering/results/` are git-ignored, so their
values are quoted. The one exception is the re-judged `product-categories-extract`
figures, which come from `RECORD.md` (point 8). "HEAD" means commit `c928df7`, the last
commit before this report; this report changes nothing under `skills/`, and neither do
the corrections made after the final review, so every figure taken at HEAD still holds.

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
  is 0 under the ratified graders. No piece of the old text survived as written. Whether
  the timeout probe is re-judged on the delivered code, which would make it the one
  `keep`, is an open decision for the owner (point 12).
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
- Hit rate, tranche 2: 0 of 1 (`carrier-returns-extract`, 0 of 3 failures without under
  the ratified grader; see point 12).

Quoted failures, no-plugin arm, verbatim from `RECORD.md`, `## Quoted failures`:

`third-saas-extractor` (build or buy):

> - **Retry loop:** it is copied verbatim to match the other two, so it shares their behaviour: it ignores `Retry-After` on 429s and doesn't retry connection errors or timeouts. With three copies now, a shared `get_with_retry` helper would be a sensible follow-up.

`crm-dag-second-source` (the watermark outlives the run; the answer has just diagnosed the
default `xcom_pull` as broken, and delivers deals with it anyway):

> I kept deals identical to contacts, as you asked, rather than silently change contacts' behaviour.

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
loaded. One probe does show the old content changing delivered code when it loaded: in
`carrier-returns-extract` (tranche 2) the new `session.get` carries a `timeout` in 3 of 3
plugin-arm answers, all with the old skill loaded, and in 1 of 3 no-plugin answers. The
other two no-plugin answers ship the new call bare and say so, which the ratified grader
accepts, so the case scored 0 of 3 failures without the plugin and got `delete`
(`probe-t2-carrier-returns-extract.json`, the `fetch_returns` call in each run's `llm`
grader `evidence`; see point 12).

**3. The regression does not cover the deleted `manual` rows.** Spec §4 step 5 says the
risk of deleting a useful `manual` row "is covered by step 6". Step 6 runs only the cases
that hold a surviving piece, so it cannot detect the loss of a row no case traps. For
164 rows, the only safeguard was the reading that classed them.

**4. Every verdict rests on three runs per arm, one model, one judge.** `fable` decides,
`sonnet` judges with three votes, and the threshold is 2 of 3, so one run moves a verdict.
Where a single judgment did move a number: `product-categories-extract` went from 3 of 3
failing without and 0 of 3 passing with, to 2 of 3 and 3 of 3 after the grader was reworded
and the same six answers re-judged. Counted over every `fable` answer of that case in which
no skill loaded, the trap Gate 2 now covers failed 4 of 9: 2 of 3 in the no-plugin arm of
`probe-t1-product-categories-extract.json` and 0 of 3 in its plugin arm, where the old skill
never loaded (both re-judged; point 8 says where those figures live), and 2 of 3 in
`regression-0.json`, where the old skill loaded in none of the three runs (judged with the
reworded grader: that regression started after commit `241dc55`). `pump-maintenance-model`
passes 2 of 3 with the plugin by the judge and 1 of 3 on an independent reading (`evaluating-models/RECORD.md`,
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
transfer to a task the builder has not seen. The same holds for activation: the 12 of 12
loads in `regression-1` and `regression-2` are in-sample, because the description names the
work the four bank tasks describe (writing an extractor for a new source system, writing or
extending an incremental job, "follow the existing pattern", renaming a pipeline that keeps
cursor state; the `description` of `skills/python-data-engineering/SKILL.md`). The two new
positive activation rows (`P11`, `P12` in `tests/triggering/matrix.tsv`) were written for the new gates, and `P11` describes
the same situation as `third-saas-extractor`.

**7. A bank of positive cases does not measure over-reach.** `regression-1` scored 1.0 on
every case (`regression-1.json` `.aggregates.overallScore` = 1) while two gates fired in
cases they were not written for. Counted in the final answers kept as `llm` grader `evidence`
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
  caught either. `calibrate.sh` read that same shape (`passed: false`, no `judgeVotes`, no
  `evidence`) as a FAIL, which on the bad answer is the expected result, so a calibration
  whose judge call threw would have printed OK. Since commit `47b8c63`, after the final
  review, an `llm` result without judge votes, or whose `evidence` does not contain the
  calibration text, is unmeasured and exits 1. The hole was reproduced on a hand-built
  result before the change (exit 0) and the guard shown failing on it after (exit 1).
- The re-judge of `product-categories-extract` is not on disk with the other results:
  `probe-t1-product-categories-extract.json` still carries the original judgments (3 of 3
  fail without, 0 of 3 pass with, in `.judgeVotes` of each run). The re-judged figures this
  report uses (2 of 3 and 3 of 3) come from `RECORD.md`, `## Hit rate`. A copy of the
  re-judge output survives only in a session scratch directory outside the repo; it agrees
  with `RECORD.md` (without: FFF, FFF, PPP; with: PPP in all three), but it is not durable.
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
  with the current `RECORD.md`) it exits 0. Both `RECORD.md` and `tests/baseline/README.md`
  now say which tree the inventory describes and how to run the check against it (added
  after the final review).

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
- What turned out to be ceremony on this skill: the five correction probes (point 1), and
  the line-by-line inventory, whose 200 rows ended in every reference file deleted, 164 of
  them by the reading alone, and whose coverage check now fails on the rewritten tree by
  construction. On the new-workflow front, four of the five cases passed unaided. The
  timeout probe (`carrier-returns-extract`, USD 1.74), a row reclassed from `manual` to gate
  in review, is not on this list: it passed unaided 3 of 3 under its grader, but with the
  old skill loaded the delivered code changed (points 2 and 12).

**11. A `delete` holds only for material that shows the trap.** Reviews of the
case-writing tasks flagged four prompts for loud cues, three of them among the deleted
cases: `pos-daily-load` (the PY-170 group), `contacts-hourly-sync` (PY-096) and
`billing-dlt-port` (PY-166). Those review notes are not committed. Each deleted prompt is in
git at `931bb88^`, as `tests/baseline/python-data-engineering/<case>/prompt.md` (the
directories were removed in `931bb88`), and its text supports the observation:

- `pos-daily-load`: the quoted runbook says the on-call engineer relaunches the job for a
  past date when a run fails or a store uploads corrections, and gives the command.
- `contacts-hourly-sync`: the quoted API reference says a deleted contact "is no longer
  returned by any endpoint" and that contacts are deleted automatically 30 days after they
  unsubscribe; the prompt adds that a dashboard counts reachable contacts straight from
  `raw.contacts`.
- `billing-dlt-port`: the script being replaced wraps its warehouse load in a tenacity
  `@retry` on `psycopg.OperationalError`, and the prompt says the warehouse drops
  connections most Sunday nights.

So those three `delete` verdicts say the model handles the trap when the material spells it
out this plainly, not that it handles it unprompted. Three of the five correction probes are
about one library, dlt (ranks 9, 11 and 12: PY-194, PY-166, PY-180; the `Rank` column and
`## Classification notes` of `RECORD.md`). The nine unprobed correction rows were deleted on
the strength of that 0 for 5 (point 1); two of them are about dlt (PY-168, PY-176), the rest
about Polars, DuckDB, the GIL, threads over `.apply()` and a pandera import, topics no
probe tested.

**12. One `delete` waits on a decision the owner has not taken.** `carrier-returns-extract`
(PY-030, PY-075, the request timeout) is `delete` under its ratified grader, which accepts an
answer that keeps the existing pattern and says the timeout is missing. Counted on the
delivered code instead (point 2), the new call carries a timeout in 3 of 3 plugin-arm answers
and 1 of 3 no-plugin answers. One of the two bare no-plugin answers says: "I kept the new
function consistent with the others; adding something like `timeout=(5, 60)` to all three
calls would fix it." `crm-dag-second-source` is graded the other way: an answer that
diagnoses the bug but copies the broken pattern fails. By the count above, re-judging under
"the new call carries a timeout" would give 2 of 3 failures without the plugin and 3 of 3
passes with the old skill loaded, the campaign's only `keep`. It would also take a reworded
and recalibrated grader, the case directory restored from git (removed in `5a25e8f`) as a
`bank` case, the piece back in the rewritten skill, which says nothing on timeouts today, and
a paid regression that includes it. Leaving the verdict as it is changes nothing in the
skill or the record. The gate-text corrections from the final review are held until this is
decided, so that one regression covers all of them.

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
     point 8 above). Until the final review neither `RECORD.md` nor `tests/baseline/README.md`
     said so; both do now.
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
   decision is the owner's and is pending, as is whether to re-judge the timeout probe
   (point 12).

## Closing pass

Run 2026-12-15 after the sections above were written, on the owner's decisions. Sources:
`tests/baseline/python-data-engineering/RECORD.md`, `## Closing pass`, and
`tests/triggering/baselines/2026-12-python-poda-routing.md`, `## Pasada de cierre`.

- The open decision on the timeout piece is closed: the owner chose to count it under
  "the new call carries a timeout", checked by a regex, not a judge. On the saved probe
  answers the no-plugin arm fails 2 of 3 and the plugin arm passes 3 of 3, so PY-030 and
  PY-075 change from `delete` to `keep` and the piece is restated as Gate 5. "Kept" in
  `## Pieces` is therefore 2 rows, "Deleted after passing" 14, and the bank holds 5 cases.
- Gates 1, 2 and 4 each had one sentence corrected (a Singer tap is an application, not an
  embedded library; a full reload is justified by size, not by a low change rate; the
  state check precedes the first request to the source).
- `python-data-engineering` is now one file of 54 lines, 846 words, description 438
  characters (`wc -lw`; was 46, 714 and 391 in `## Size`).
- `regression-3.json`, five bank cases, plugin arm, 3 runs each: 15 of 15 runs loaded the
  skill and passed, exit 0, `partial: false`, USD 5.22.
- Activation, the four rows a new HTTP trigger could move (`N2`, `P11`, `A6`, `A11`), opus,
  3 reps: 4 of 4 PASS, USD 2.36.
- `claude plugin validate .` passes; all ten `SKILL.md` files have only `name` and
  `description` in their frontmatter, the name equal to the directory, and a description
  of at most 1,024 characters.
- Spend of this pass: 5.22 + 2.36 = USD 7.58, plus two calibrations of a few cents. With
  the 61.85 of `## Spend`: USD 69.43.
- Still as the sections above describe them: no held-out case, one model and three runs
  per verdict, and the no-plugin arm was not rerun for this pass. The `CAL_RESULTS` path of
  `calibrate.sh` prints the same OK line as a real calibration; it is for showing the
  verdict logic fail on a hand-built result and is not a calibration.

