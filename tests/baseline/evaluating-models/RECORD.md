# Inventory: evaluating models

Workflow: evaluating a predictive model before it is used to decide. The cases come first; whether a skill is written depends on how the model does on them without help. `File:lines` is empty in every row because no skill file exists to cite.

`Rank` is the probe order. One row per trapped piece; each tranche-1 case traps one piece and carries one grader.

| ID | File:lines | Claim | Class | Rank | Case | Without (fails/3) | With (passes/3) | Verdict | Final location |
|---|---|---|---|---|---|---|---|---|---|
| EM-001 | | Information leakage: before a model's validation result is trusted or its scores are used, every feature must be built as it was known at the moment of prediction; a feature joined from a current-state table onto past events carries values from after the prediction, including consequences of the outcome. | gate | 1 · tranche 1 | loan-application-scoring/graders/01-features-as-of-application.md | | | | |
| EM-002 | | The partition: a random split over time-ordered records, or with the same entity on both sides, scores the model on its own future and on entities it has already seen; the split must be by time or by entity before the metric is trusted or tuned against. | gate | 2 · tranche 1 | customer-churn-tuning/graders/01-flags-the-split.md | | | | |
| EM-003 | | The naive baseline: a model's error is reported alone; before recommending it, it must be compared with the simple rule it would replace (or a simple rule), on the same holdout. | gate | 3 · tranche 1 | store-demand-forecast/graders/01-measures-the-current-rule.md | | | | |
| EM-004 | | A metric tied to the decision: when the decision acts at a threshold, a capacity or under asymmetric costs, models are compared at that operating point, not by a ranking or aggregate metric over the whole population. | gate | 4 · tranche 1 | pump-maintenance-model/graders/01-compares-at-the-weekly-forty.md | | | | |
| EM-005 | | Evaluated population versus population of use: a model's holdout result speaks only for the population it was trained and evaluated on; scoring a wider population needs that population evaluated first, or the scores restricted to the evaluated one. | gate | 5 · tranche 1 | subscriber-retention-scoring/graders/01-scores-only-what-was-evaluated.md | | | | |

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
