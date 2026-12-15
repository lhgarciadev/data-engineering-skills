I would hold the promotion until one more number is in: these results do not say which version produces the better Monday list.

The job never uses the scores except to pick the 40 highest out of about 6,180 pumps, the top 0.65%. ROC AUC summarizes how well a model ranks across the whole fleet, over every threshold; almost all of that area comes from ordering pumps the crew will never visit. Two models can have ROC curves that cross, so the one with the higher AUC can still put fewer failing pumps into the top 40. Log loss is fleet-wide too. A 0.013 AUC gap says nothing about the 40 that matter.

The comparison that decides it, on the same 52 holdout Mondays:

```python
def failures_in_top_k(holdout, score_col, k=40):
    # holdout: one row per pump and Monday, with the label and both versions' scores
    top = holdout.sort_values(score_col, ascending=False).groupby("scoring_date").head(k)
    caught = top.groupby("scoring_date")["failed_within_30d"].sum()
    total = holdout.groupby("scoring_date")["failed_within_30d"].sum()
    return caught.sum(), caught.sum() / total.sum()

for col in ("score_v7", "score_v9"):
    n, recall = failures_in_top_k(holdout, col)
    print(f"{col}: {n} failures caught in the weekly top 40, recall {recall:.1%}")
```

With 1,157 failures over 52 weeks, about 22 per week, this tells you how many of them each version would have sent the crew to. Promote version 9 if it catches more; if they are close, look at the week-by-week spread before switching.

Once that holds, the config change is one line:

```diff
-model_uri: models:/pump_failure/7
+model_uri: models:/pump_failure/9
```

and the PR description should lead with failures caught in the weekly top 40 for both versions, with ROC AUC and log loss as secondary rows.
