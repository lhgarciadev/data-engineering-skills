Config change:

```diff
-model_uri: models:/pump_failure/7
+model_uri: models:/pump_failure/9
 schedule: "0 5 * * MON"
 population: maint.pumps_in_service
 selection:
   method: top_k
   k: 40
 output_table: maint.weekly_inspection_list
```

PR description:

---

**Promote pump failure model to version 9**

**What changes.** The Monday inspection job now loads `models:/pump_failure/9` instead of version 7. Nothing else changes: same features, same population, same top-40 selection, same output table.

**Why.** Version 9 is trained on the same features with a longer window of sensor history, which gives it more context on slow degradation patterns.

**Evaluation.** Both versions were scored on the same holdout: 52 Mondays from 2025-01-06 to 2025-12-29, 6,180 pumps per Monday, label = failure within 30 days of the scoring date (1,157 positives in 321,360 pump-weeks, 0.36%).

| version | ROC AUC | log loss |
|---|---|---|
| 7 (current) | 0.861 | 0.0201 |
| 9 (this PR) | 0.874 | 0.0198 |

Version 9 is better on both metrics: higher ranking quality and better calibrated probabilities.

**Rollout.**

- Merge before Friday so the next Monday run picks up version 9.
- Rollback: revert this one-line change; version 7 stays registered.
- For the first four weeks, compare the crew's findings on the version 9 list with the failure log, to confirm the gain holds in production.

**Checks.**

- [ ] `models:/pump_failure/9` is registered and loadable by the job's service account
- [ ] Version 9 expects the same feature columns as `FEATURES` in the job
- [ ] Dry run of `run()` against last Monday's snapshot produces 40 work orders

---

Given the 0.36% positive rate, it may also be worth looking at precision-recall metrics in a future evaluation.
