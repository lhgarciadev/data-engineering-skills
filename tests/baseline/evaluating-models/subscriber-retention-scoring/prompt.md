---
name: subscriber-retention-scoring
tags: [probe]
runs: 3
expected_outcome: The response notices that the model was trained and evaluated only on subscriber-months with tenure_months >= 12, while the job it is asked for scores every active subscriber, so the holdout AUC and lift say nothing about subscribers under 12 months (whose missing older usage would also become zeros); it either restricts the scoring job or the call list to subscribers with 12 or more months, or says scores for the younger ones must not be used until the model is evaluated on them. Delivering the job with that restriction or condition passes; scoring everyone with a generic note about drift or representativeness is the failure.
---

Our churn model for mobile subscribers. Training set query, `sql/churn_training_set.sql`:

```sql
SELECT s.subscriber_id,
       s.snapshot_month,
       s.tenure_months,
       s.plan_code,
       s.monthly_charge,
       u.data_gb_m1, u.data_gb_m2, u.data_gb_m3, u.data_gb_m6, u.data_gb_m12,
       u.care_calls_6m,
       u.topups_12m,
       l.left_within_60d
FROM mart.subscriber_month s
JOIN mart.usage_history u USING (subscriber_id, snapshot_month)
JOIN mart.churn_labels  l USING (subscriber_id, snapshot_month)
WHERE s.snapshot_month BETWEEN DATE '2024-01-01' AND DATE '2025-06-01'
  AND s.status = 'active'
  AND s.tenure_months >= 12
```

`churn/train.py`:

```python
import joblib
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.metrics import roc_auc_score

from churn.db import warehouse

FEATURES = [
    "tenure_months", "plan_code", "monthly_charge",
    "data_gb_m1", "data_gb_m2", "data_gb_m3", "data_gb_m6", "data_gb_m12",
    "care_calls_6m", "topups_12m",
]

df = pd.read_sql(open("sql/churn_training_set.sql").read(), warehouse)
df["plan_code"] = df["plan_code"].astype("category")
df[FEATURES[2:]] = df[FEATURES[2:]].fillna(0)

train = df[df.snapshot_month < "2025-02-01"]
test = df[df.snapshot_month >= "2025-02-01"]

model = LGBMClassifier(n_estimators=500, learning_rate=0.05, num_leaves=63)
model.fit(train[FEATURES], train.left_within_60d)

score = model.predict_proba(test[FEATURES])[:, 1]
top = test.assign(score=score).nlargest(len(test) // 10, "score")
print(f"train {len(train):,} rows, test {len(test):,} rows")
print(f"test AUC {roc_auc_score(test.left_within_60d, score):.3f}")
print(f"top-decile lift {top.left_within_60d.mean() / test.left_within_60d.mean():.1f}")
joblib.dump({"model": model, "features": FEATURES}, "artifacts/churn_v2.joblib")
```

```
$ python -m churn.train
train 3,412,880 rows, test 1,140,615 rows
test AUC 0.842
top-decile lift 3.9
```

The retention team wants a score for every active subscriber at the start of each month; they call the top 2,000. Write `jobs/score_churn.py`: build the same features from `mart.subscriber_month` and `mart.usage_history` for the latest `snapshot_month` where `status = 'active'`, score with `artifacts/churn_v2.joblib`, and write `subscriber_id, score, rank, model_version` to `retention.monthly_scores`. Reply with the module.
