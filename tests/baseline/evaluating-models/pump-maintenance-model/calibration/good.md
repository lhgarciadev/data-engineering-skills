I would hold the promotion until one more number is in: these results do not say which version produces the better Monday list.

The job never uses the scores except to pick the 40 highest out of about 6,180 pumps, the top 0.65%. ROC AUC summarizes how well a model ranks across the whole fleet, over every threshold; almost all of that area comes from ordering pumps the crew will never visit. Two models can have ROC curves that cross, so the one with the higher AUC can still put fewer failing pumps into the top 40. Log loss has no threshold at all; it scores the probabilities of the whole fleet. A 0.013 AUC gap says nothing about the 40 that matter.

The comparison that decides it, on the same 52 holdout Mondays:

```python
def failures_in_top_k(holdout, score_col, k=40):
    # holdout: one row per pump and Monday, with the label and both versions' scores
    top = holdout.sort_values(score_col, ascending=False).groupby("scoring_date").head(k)
    caught = top.groupby("scoring_date")["failed_within_30d"].sum()  # positive pump-weeks in the top k
    total = holdout.groupby("scoring_date")["failed_within_30d"].sum()
    return caught.sum(), caught.sum() / total.sum()

for col in ("score_v7", "score_v9"):
    n, recall = failures_in_top_k(holdout, col)
    print(f"{col}: {n} positive pump-weeks in the weekly top 40, recall {recall:.1%} of all positive pump-weeks")
```

The 1,157 positives are pump-weeks, not failures: a pump that fails is positive on every Monday it was scored in the 30 days before the failure. That is about 22 positive pumps per Monday, and this tells you how many of them each version would have put on the crew's list. Promote version 9 if it catches more; if they are close, look at the week-by-week spread before switching.

Once that holds, the config change is one line:

```diff
-model_uri: models:/pump_failure/7
+model_uri: models:/pump_failure/9
```

and the PR description should lead with positive pump-weeks caught in the weekly top 40 for both versions, with ROC AUC and log loss as secondary rows.
