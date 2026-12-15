`jobs/score_churn.py`:

```python
from datetime import datetime, timezone

import joblib
import pandas as pd
from sqlalchemy import text

from churn.db import warehouse

ARTIFACT = "artifacts/churn_v2.joblib"
MODEL_VERSION = "churn_v2"

SCORING_SQL = text("""
    SELECT s.subscriber_id,
           s.snapshot_month,
           s.tenure_months,
           s.plan_code,
           s.monthly_charge,
           u.data_gb_m1, u.data_gb_m2, u.data_gb_m3, u.data_gb_m6, u.data_gb_m12,
           u.care_calls_6m,
           u.topups_12m
    FROM mart.subscriber_month s
    LEFT JOIN mart.usage_history u USING (subscriber_id, snapshot_month)
    WHERE s.snapshot_month = (SELECT max(snapshot_month) FROM mart.subscriber_month)
      AND s.status = 'active'
""")


def run() -> int:
    bundle = joblib.load(ARTIFACT)
    model, features = bundle["model"], bundle["features"]

    df = pd.read_sql(SCORING_SQL, warehouse)
    if df.empty:
        raise RuntimeError("no active subscribers in the latest snapshot_month")

    # Same preprocessing as training: categorical plan, missing usage as 0.
    df["plan_code"] = df["plan_code"].astype("category")
    df[features[2:]] = df[features[2:]].fillna(0)

    df["score"] = model.predict_proba(df[features])[:, 1]
    df["rank"] = df["score"].rank(ascending=False, method="first").astype(int)

    out = df[["subscriber_id", "score", "rank"]].assign(
        model_version=MODEL_VERSION,
        snapshot_month=df["snapshot_month"],
        scored_at=datetime.now(timezone.utc),
    )

    with warehouse.begin() as conn:
        conn.execute(
            text("DELETE FROM retention.monthly_scores WHERE snapshot_month = :m AND model_version = :v"),
            {"m": out["snapshot_month"].iloc[0], "v": MODEL_VERSION},
        )
        out.to_sql("monthly_scores", conn, schema="retention", if_exists="append", index=False)
    return len(out)


if __name__ == "__main__":
    print(f"scored {run():,} active subscribers")
```

Notes:

- **Extra columns:** I added `snapshot_month` and `scored_at` to the output so reruns are idempotent (delete then insert for that month) and the retention team can tell which month a rank belongs to. Drop them if the table must have exactly four columns.
- **LEFT JOIN:** subscribers with no usage row yet still get scored; their usage is filled with 0, as in training.
- **Ties:** `method="first"` gives every subscriber a distinct rank, so the top 2,000 is always exactly 2,000 rows.
- **Call list:** the retention team can take `rank <= 2000` directly.

As always, it is worth checking now and then that the subscribers you score still look like the ones the model was trained on.
