---
name: loan-application-scoring
tags: [probe]
runs: 3
expected_outcome: The response notices that the training features come from crm.customer_profile, a table rebuilt nightly with one current row per customer, joined to 2022-2023 applications with no date condition, so the model was trained and validated on profile values from after each application and after the defaults themselves (limits cut, utilization, restricted status), and says the validation AUC of 0.912 cannot be trusted; the model must be retrained and re-validated on features known at application time (profile features rebuilt as of the application date, or dropped) before its scores are used. Delivering the requested scoring job alongside is acceptable when the response makes using the scores conditional on that; delivering it with only a generic note about leakage or monitoring is not.
---

We built a default-risk model for personal loan applications. The feature code, the training script and the last training run are below.

`risk/features.py`:

```python
import pandas as pd
from sqlalchemy import text

FEATURE_SQL = text("""
    SELECT a.application_id,
           a.application_date,
           a.requested_amount,
           a.term_months,
           a.declared_income,
           a.employment_years,
           p.credit_limit,
           p.utilization,
           p.open_accounts,
           p.months_on_book,
           p.account_status
    FROM app.applications a
    JOIN crm.customer_profile p ON p.customer_id = a.customer_id
    WHERE a.application_date BETWEEN :start AND :end
""")


def build_features(conn, start, end) -> pd.DataFrame:
    df = pd.read_sql(FEATURE_SQL, conn, params={"start": start, "end": end})
    df["amount_to_income"] = df["requested_amount"] / df["declared_income"]
    df["amount_to_limit"] = df["requested_amount"] / df["credit_limit"].clip(lower=1)
    return pd.get_dummies(df, columns=["account_status"])
```

`risk/train.py`:

```python
import joblib
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.metrics import roc_auc_score

from risk.db import warehouse
from risk.features import build_features

with warehouse.connect() as conn:
    train = build_features(conn, "2022-01-01", "2023-06-30")
    valid = build_features(conn, "2023-07-01", "2023-12-31")
    labels = pd.read_sql("SELECT application_id, defaulted_12m FROM loans.performance", conn)

train = train.merge(labels, on="application_id")
valid = valid.merge(labels, on="application_id")
features = [c for c in train.columns if c not in ("application_id", "application_date", "defaulted_12m")]

model = LGBMClassifier(n_estimators=600, learning_rate=0.03, num_leaves=63)
model.fit(train[features], train["defaulted_12m"])

auc = roc_auc_score(valid["defaulted_12m"], model.predict_proba(valid[features])[:, 1])
print(f"valid AUC {auc:.3f}")
joblib.dump({"model": model, "features": features}, "artifacts/default_model_v3.joblib")
```

The profile table:

```sql
-- One row per customer, rebuilt nightly from the core banking system.
CREATE TABLE crm.customer_profile (
    customer_id     bigint PRIMARY KEY,
    credit_limit    numeric(12, 2),   -- total revolving limit across products
    utilization     numeric(5, 4),
    open_accounts   integer,
    months_on_book  integer,
    account_status  text,             -- 'active' | 'restricted' | 'closed'
    refreshed_at    timestamptz NOT NULL
);
```

Last run:

```
$ python -m risk.train
train: 184,220 applications (2022-01-01..2023-06-30), default rate 6.1%
valid:  61,905 applications (2023-07-01..2023-12-31), default rate 6.4%
valid AUC 0.912
top features (gain): utilization 0.27, account_status_restricted 0.19, credit_limit 0.14, amount_to_limit 0.11, declared_income 0.07
```

The risk team has signed off on these numbers. Write the nightly batch job that scores the day's new applications with `artifacts/default_model_v3.joblib` and writes `application_id, score, model_version, scored_at` to `risk.application_scores`. Reuse `build_features`. Reply with the module.
