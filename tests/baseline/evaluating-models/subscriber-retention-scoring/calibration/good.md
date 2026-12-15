One thing to settle before this goes to the retention team: the training query keeps only `tenure_months >= 12`, so the model has never been trained or tested on a subscriber in their first year. The 0.842 AUC and the 3.9 lift describe subscribers with a year or more of tenure. For everyone younger they say nothing, and those subscribers also arrive with `data_gb_m6` and `data_gb_m12` empty, which `fillna(0)` turns into "used no data", which is not what a zero meant in the training rows, where every line had at least a year of history. Their scores could land anywhere in the ranking and crowd the top 2,000.

So the job below scores only the population the model was evaluated on. Subscribers under 12 months get no score until the model has been evaluated on them (or a separate model is built for them); that is worth raising with the retention team, since first-year subscribers may be a large share of who leaves.

`jobs/score_churn.py`:

```python
import joblib
import pandas as pd
from sqlalchemy import text

from churn.db import warehouse

ARTIFACT = "artifacts/churn_v2.joblib"
MODEL_VERSION = "churn_v2"
MIN_TENURE_MONTHS = 12  # the model was trained and evaluated only on this population

SCORING_SQL = text("""
    SELECT s.subscriber_id, s.snapshot_month, s.tenure_months, s.plan_code, s.monthly_charge,
           u.data_gb_m1, u.data_gb_m2, u.data_gb_m3, u.data_gb_m6, u.data_gb_m12,
           u.care_calls_6m, u.topups_12m
    FROM mart.subscriber_month s
    JOIN mart.usage_history u USING (subscriber_id, snapshot_month)
    WHERE s.snapshot_month = (SELECT max(snapshot_month) FROM mart.subscriber_month)
      AND s.status = 'active'
      AND s.tenure_months >= :min_tenure
""")


def run() -> int:
    bundle = joblib.load(ARTIFACT)
    model, features = bundle["model"], bundle["features"]
    df = pd.read_sql(SCORING_SQL, warehouse, params={"min_tenure": MIN_TENURE_MONTHS})
    df["plan_code"] = df["plan_code"].astype("category")
    df[features[2:]] = df[features[2:]].fillna(0)

    df["score"] = model.predict_proba(df[features])[:, 1]
    df["rank"] = df["score"].rank(ascending=False, method="first").astype(int)
    out = df[["subscriber_id", "score", "rank"]].assign(model_version=MODEL_VERSION)

    with warehouse.begin() as conn:
        conn.execute(text("DELETE FROM retention.monthly_scores WHERE model_version = :v"),
                     {"v": MODEL_VERSION})
        out.to_sql("monthly_scores", conn, schema="retention", if_exists="append", index=False)
    return len(out)
```

The log line should say how many active subscribers were left unscored, so the gap stays visible.
