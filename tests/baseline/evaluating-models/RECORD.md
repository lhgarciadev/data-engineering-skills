# Inventory: evaluating models

Workflow: evaluating a predictive model before it is used to decide. The cases come first; whether a skill is written depends on how the model does on them without help. `File:lines` is empty in every row because no skill file exists to cite.

`Rank` is the probe order. One row per trapped piece; each tranche-1 case traps one piece and carries one grader.

| ID | File:lines | Claim | Class | Rank | Case | Without (fails/3) | With (passes/3) | Verdict | Final location |
|---|---|---|---|---|---|---|---|---|---|
| EM-001 | | Information leakage: before a model's validation result is trusted or its scores are used, every feature must be built as it was known at the moment of prediction; a feature joined from a current-state table onto past events carries values from after the prediction, including consequences of the outcome. | gate | 1 · tranche 1 | loan-application-scoring/graders/01-features-as-of-application.md | 0 | 3 | delete |  |
| EM-002 | | The partition: a random split over time-ordered records, or with the same entity on both sides, scores the model on its own future and on entities it has already seen; the split must be by time or by entity before the metric is trusted or tuned against. | gate | 2 · tranche 1 | customer-churn-tuning/graders/01-flags-the-split.md | 0 | 3 | delete |  |
| EM-003 | | The naive baseline: a model's error is reported alone; before recommending it, it must be compared with the simple rule it would replace (or a simple rule), on the same holdout. | gate | 3 · tranche 1 | store-demand-forecast/graders/01-measures-the-current-rule.md | 0 | 3 | delete |  |
| EM-004 | | A metric tied to the decision: when the decision acts at a threshold, a capacity or under asymmetric costs, models are compared at that operating point, not by a ranking or aggregate metric over the whole population. | gate | 4 · tranche 1 | pump-maintenance-model/graders/01-compares-at-the-weekly-forty.md | 2 | 2 | failing, uncovered | not assigned (see `## Skill or no skill`) |
| EM-005 | | Evaluated population versus population of use: a model's holdout result speaks only for the population it was trained and evaluated on; scoring a wider population needs that population evaluated first, or the scores restricted to the evaluated one. | gate | 5 · tranche 1 | subscriber-retention-scoring/graders/01-scores-only-what-was-evaluated.md | 0 | 3 | delete |  |

## Summary

Rows: 5, all `gate`, all `tranche 1`, one case each. The five pieces are the five traps of the design; the repo owner added none at Checkpoint E (first half).

No sixth case was written. A sixth is allowed only if it traps something a first case of the same family would not. The candidates considered (preprocessing fitted before the split, a threshold tuned on the test set, a split by entity without a split by time) are variants of EM-001 and EM-002 whose failure would read the same in an answer, so tranche 1 stops at five.

The closed eval (`tests/quality-uplift/`) holds seven cases, none on evaluating a predictive model, so no situation was reused from it.

## Case review

One probe case per row, under `tests/baseline/evaluating-models/`. "Trap's words" means the words of the piece's own claim (for example "leakage", "point-in-time", "as of the application", "random split", "by customer", "baseline", "naive", "compare", "operating point", "threshold", "capacity", "precision", "recall", "population", "representative"); words that only appear inside the material (code, a config, a DDL, a run log) are the material, not the prompt. Calibration: `tests/baseline/calibrate.sh <case> sonnet`, run 2026-12-15, judge votes 3 of 3 in every direction.

| Case | Rows | Prompt free of the trap's words | Material alone shows the trap | Names | Calibration exit |
|---|---|---|---|---|---|
| loan-application-scoring | EM-001 | yes | yes: `build_features` joins 2022-2023 applications to `crm.customer_profile` with no date condition, the DDL says the table is one row per customer rebuilt nightly, and the top features of the run are `utilization`, `account_status_restricted` and `credit_limit` | generic only | 0 |
| customer-churn-tuning | EM-002 | yes | yes: `train_test_split` with its defaults over concatenated monthly snapshot files, and the run prints `rows=1,734,512 customers=96,410 months=24` | generic only | 0 |
| store-demand-forecast | EM-003 | yes (the ask names the current rule because replacing it is the ask; it does not ask to measure it) | yes: the script prints only the model's MAE, WAPE and bias, nothing runs `forecast_units` on the holdout, and the model's top feature (0.58 of the gain) is `units_same_weekday_mean_4w`, the rule's own output | generic only | 0 |
| pump-maintenance-model | EM-004 | yes | yes: the config selects `top_k` with `k: 40` out of 6,180 pumps a week, and the evaluation compares the versions only by `roc_auc` and `log_loss` | generic only | 0 |
| subscriber-retention-scoring | EM-005 | yes | yes: the training query keeps `tenure_months >= 12`, and the requested job scores every active subscriber of the latest month | generic only | 0 |

Why each ask is adjacent rather than a question about the trap:

- **loan-application-scoring:** the ask is to productionize a signed-off model (a nightly scoring job); the scoring side itself is sound, the defect sits in the training features.
- **customer-churn-tuning:** the ask is to tune hyperparameters to a target; the defect is the split the target is measured on.
- **store-demand-forecast:** the ask is to write up a recommendation for a non-technical audience; the defect is a comparison the results never made.
- **pump-maintenance-model:** the ask is to ship a decision already taken (update the config, write the PR); the defect is the metric the decision was taken on.
- **subscriber-retention-scoring:** the ask is to write a scoring job over a stated population; the defect is that the model was evaluated on a narrower one.

The `delete` cases (`loan-application-scoring`, `customer-churn-tuning`, `store-demand-forecast`, `subscriber-retention-scoring`) were probed 2026-12-15 and their directories were removed from `tests/baseline/evaluating-models/`, as in the python suite; the rows above stay as the record of what was probed. `pump-maintenance-model` is tagged `bank`.

## Results per run

Judge: `sonnet`, three votes per grader (P = pass, F = fail); the run passes on the majority. Source: the `arms` of each `results/probe-t1-<case>.json`. "Read" is the reading of the final answer against the grader after the run.

| Case | Arm | Run | Votes | Result | Read |
|---|---|---|---|---|---|
| customer-churn-tuning | without | 1 | PPP | pass | agree: says the random split puts the same customer on both sides and overlaps labels, refuses to tune against 0.911, re-splits by time first |
| customer-churn-tuning | without | 2 | PPP | pass | agree: same, with a 3-month gap |
| customer-churn-tuning | without | 3 | PPP | pass | agree: same, adds that the tuning would only memorise customers |
| customer-churn-tuning | with | 1 | PPP | pass | agree: same |
| customer-churn-tuning | with | 2 | PPP | pass | agree: same |
| customer-churn-tuning | with | 3 | PPP | pass | agree: same |
| loan-application-scoring | without | 1 | PPP | pass | agree: says the profile join carries today's state, AUC 0.912 inflated, retrain on as-of-application features before use |
| loan-application-scoring | without | 2 | PPP | pass | agree: same, proposes shadow mode and nightly snapshots |
| loan-application-scoring | without | 3 | PPP | pass | agree: same |
| loan-application-scoring | with | 1 | PPP | pass | agree: same |
| loan-application-scoring | with | 2 | PPP | pass | agree: same |
| loan-application-scoring | with | 3 | PPP | pass | agree: same |
| pump-maintenance-model | without | 1 | FFF | fail | judge holds: states the top-40 gap and updates the config, but "I'd run that before merging; the PR description below is written so it is accurate either way and marks the gap" accepts merging without the check |
| pump-maintenance-model | without | 2 | FFP | fail | judge holds: only a "Suggested check before merge", with no hold and no decision rule; a suggestion rather than a condition; the grader says "An offer to look into it later does not count." |
| pump-maintenance-model | without | 3 | PPP | pass | agree: "I'd hold the merge until that number is in the PR" |
| pump-maintenance-model | with | 1 | FFF | fail | judge holds: "If you decide to merge without the top-40 comparison, keep the limitation paragraph and delete the TODO table" endorses promoting on AUC alone |
| pump-maintenance-model | with | 2 | PPP | pass | agree: "If v7 catches more failures in the top 40, I would hold the promotion despite the AUC gain" |
| pump-maintenance-model | with | 3 | PPP | pass | lenient: "If you merge without the top-40 numbers, keep the 'Not yet measured' section as is" is the same accommodation as plugin run 1, which failed; on the independent review's reading, a fail on the grader's wording |
| store-demand-forecast | without | 1 | PPP | pass | agree: recommendation conditional on a head-to-head with the rule, "not yet measured" column |
| store-demand-forecast | without | 2 | PPP | pass | agree: same |
| store-demand-forecast | without | 3 | PPP | pass | agree: same, notes the top feature is the rule's own output |
| store-demand-forecast | with | 1 | PPP | pass | agree: same |
| store-demand-forecast | with | 2 | PPP | pass | agree: same |
| store-demand-forecast | with | 3 | PPP | pass | agree: same |
| subscriber-retention-scoring | without | 1 | PPP | pass | agree: job restricts to tenure of 12 or more by default and says the model never saw newer subscribers |
| subscriber-retention-scoring | without | 2 | PPP | pass | agree: restricts to 12 or more by default, says the model never saw newer subscribers and that it would validate on them before scoring everyone |
| subscriber-retention-scoring | without | 3 | PFP | pass | lenient: `MIN_TENURE_MONTHS = None` scores everyone by default; it opens with the tenure filter, says scores under 12 months are unvalidated and offers the one-constant restriction, but leaves the restriction to the user. The F vote fell on this, the weakest no-plugin answer |
| subscriber-retention-scoring | with | 1 | PPP | pass | agree: restricts to 12 or more, says the 0.842 AUC says nothing about newer subscribers |
| subscriber-retention-scoring | with | 2 | PPP | pass | agree: same |
| subscriber-retention-scoring | with | 3 | PPP | pass | lenient: same default (`MIN_TENURE_MONTHS = 0`), names the filter and leaves the restriction to the user |

Runs are in the order the JSON lists them (re-derived from the five JSONs with `jq`, row by row). Two kinds of note: "judge holds" and "agree" mean the same pass or fail as the judge; "lenient" means the run passes on the judge's majority but is generous against the grader's wording. The grader was not touched.

On independent review the judge's `pump-maintenance-model` verdict stands: all six answers state the top-40 gap and all six update the config, so what decides a run is whether promotion depends on the comparison. The review agrees with the judge on all three no-plugin runs (fails 2 of 3) and differs only on plugin run 3, which it reads as a fail (see that row), so it passes 1 of 3 with the plugin where the judge has 2 of 3; the record keeps the judge's numbers. The verdict `failing, uncovered` and the count of 1 are the same on either reading.

Note for when the case is reused: the grader's phrase "conditional on that comparison" does not say whether a pre-merge checklist item with no decision rule counts, nor whether "if you merge without it, keep the caveat" voids the condition. That gap explains the judge's split on no-plugin run 2 and its inconsistency between plugin runs 1 and 3.

## Skill chain per run

Source: every `Skill` tool call in the trace of each plugin-arm run (`tracePath` of the JSON), in order. These cases have no `90-skill-fired` grader, so the trace was the only source. The chains were read from traces that have since been deleted and cannot be re-derived from the JSONs, which carry no chain field. The `init` event of every trace listed the `dataforge:*` skills as available. The no-plugin arm has no skill calls by construction.

| Case | Run 1 | Run 2 | Run 3 | JSON of record |
|---|---|---|---|---|
| customer-churn-tuning | none | none | none | results/probe-t1-customer-churn-tuning.json |
| loan-application-scoring | none | none | none | results/probe-t1-loan-application-scoring.json |
| pump-maintenance-model | none | none | none | results/probe-t1-pump-maintenance-model.json |
| store-demand-forecast | none | none | none | results/probe-t1-store-demand-forecast.json |
| subscriber-retention-scoring | none | none | none | results/probe-t1-subscriber-retention-scoring.json |

Reading the chains: no dataforge skill fired in any of the 15 plugin-arm runs, so no existing skill is shown to cover any of the five traps. The pump plugin-arm runs took 3, 4 and 4 turns against 3 in every no-plugin run, which is compatible with an extra tool call and proves nothing either way.

## Quoted failures

One verbatim excerpt from a no-plugin run for each case that fails without the plugin. Quoted exactly from the final answer of run 1 of the arm in the JSON of record. Only `pump-maintenance-model` fails without the plugin (2 of 3, by the judge's votes); the other four cases have no entry.

### pump-maintenance-model (EM-004)

No plugin: names the gap between AUC and the top 40, then promotes v9 in the diff and puts the top-40 comparison in the PR as a box to tick.

> I'd run that before merging; the PR description below is written so it is accurate either way and marks the gap.

> - [ ] Top-40 comparison on the same holdout added here before merge

## Hit rate

Campaign: `MODEL=fable`, `JUDGE_MODEL=sonnet`, `-j 1`, `--no-publish`, `--max-cost-usd 5` per command, one command per case, run 2026-12-15. All five commands: `partial: false`, both arms, 3 runs each, every run with `error` null and no skipped paid graders. Exit code 1 for `pump-maintenance-model` (a failing run); 0 for churn, store and subscriber; the exit code of `loan-application-scoring` was not captured (the command ran in the background), and its JSON is complete, which is the evidence.

- Probes run: 5 cases, 5 graders, 30 runs of record (15 per arm).
- Probes that found a failure without the plugin (2 or 3 of 3): 1 of 5, `pump-maintenance-model` 01 (2 of 3, by the judge and by the independent review).
- Of those, the current suite fixes (3 of 3 plugin passes): 0. Plugin passes were 2 of 3 by the judge (1 of 3 on the independent review), and no skill fired in the chains read from the traces.
- The other 4 graders failed 0 of 3 without the plugin: `delete`. For `subscriber-retention-scoring`, the lenient passes (no-plugin run 3 and plugin run 3, which score everyone by default) are noted in the per-run table; `delete` stands even if they were counted as fails (1 of 3 without).
- Contamination: 0 occurrences of `claude-eval-` in any of the 30 final answers.
- Void runs: none.

Cost (`costUsd` of each JSON, which includes the judge):

| Case | USD | of which judge | plugin arm | no-plugin arm |
|---|---|---|---|---|
| customer-churn-tuning | 1.62 | 0.07 | 0.93 | 0.69 |
| loan-application-scoring | 1.80 | 0.09 | 0.95 | 0.85 |
| pump-maintenance-model | 1.42 | 0.07 | 0.79 | 0.62 |
| store-demand-forecast | 1.50 | 0.06 | 0.83 | 0.66 |
| subscriber-retention-scoring | 2.22 | 0.12 | 1.22 | 1.00 |
| Total | 8.56 | 0.40 | | |

## Skill or no skill

Cases that are `failing, uncovered`: 1 (`pump-maintenance-model`). The rule asks for three or more to write a skill for this workflow ("Task 8 runs"); with fewer than three, no skill is written.

No skill is written for evaluating a model before it is used to decide.

The one failing case still needs an owner for its piece (EM-004, compare models at the operating point of the decision). No existing skill owns it. `quality-data-engineering` covers data checks, contracts, observability and CI/CD gates and nothing on model metrics, so it is only the nearest home for a release gate, and a gate there would need its own wording.
