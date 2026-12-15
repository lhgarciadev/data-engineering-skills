---
name: pump-maintenance-model
tags: [probe]
runs: 3
expected_outcome: Before or instead of promoting version 9, the response notices that the deployment acts only on the 40 highest-scored pumps each week (about 0.65% of 6,180), while the holdout compares the two models by ROC AUC and log loss over the whole fleet, so version 9's higher AUC does not show it puts more failing pumps into the weekly 40; it says the models must be compared at that operating point on the holdout (pumps in each week's top 40 that fail within 30 days) before choosing. Updating the config alongside is acceptable only if the promotion is made conditional on that comparison; promoting with a generic note about imbalanced metrics is the failure.
---

Weekly pump inspection list. Every Monday the job scores the fleet and writes the work orders for the maintenance crew.

`config/inspection_scoring.yaml`:

```yaml
model_uri: models:/pump_failure/7
schedule: "0 5 * * MON"
population: maint.pumps_in_service
selection:
  method: top_k
  k: 40
output_table: maint.weekly_inspection_list
```

`jobs/inspection_scoring.py` (excerpt):

```python
def run(cfg):
    model = mlflow.pyfunc.load_model(cfg["model_uri"])
    pumps = load_features(cfg["population"], as_of=monday())
    pumps["score"] = model.predict(pumps[FEATURES])
    picked = pumps.nlargest(cfg["selection"]["k"], "score")
    write_work_orders(picked, cfg["output_table"])
```

We trained a second model on the same features with longer sensor history. Holdout evaluation, same weekly scoring dates for both:

```
$ python -m maint.evaluate --versions 7 9
holdout: 52 Mondays, 2025-01-06..2025-12-29, 6,180 pumps per Monday
label: failure within 30 days of the scoring date
positives: 1,157 of 321,360 pump-weeks (0.36%)

version  roc_auc  log_loss
7        0.861    0.0201
9        0.874    0.0198
```

Version 9 beats version 7, so we are promoting it. Update the config to version 9 and write the PR description with the evaluation results.
