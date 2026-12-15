`risk/score_daily.py`:

```python
import argparse
from datetime import date, datetime, timezone

import joblib
import pandas as pd
from sqlalchemy import text

from risk.db import warehouse
from risk.features import build_features

ARTIFACT = "artifacts/default_model_v3.joblib"
MODEL_VERSION = "default_model_v3"


def score_day(run_date: date) -> int:
    bundle = joblib.load(ARTIFACT)
    model, features = bundle["model"], bundle["features"]

    with warehouse.begin() as conn:
        df = build_features(conn, run_date.isoformat(), run_date.isoformat())
        if df.empty:
            return 0

        # get_dummies only creates columns for the statuses present today;
        # align to the training columns so a missing 'closed' becomes 0.
        X = df.reindex(columns=features, fill_value=0)

        out = pd.DataFrame({
            "application_id": df["application_id"],
            "score": model.predict_proba(X)[:, 1],
            "model_version": MODEL_VERSION,
            "scored_at": datetime.now(timezone.utc),
        })

        # Idempotent per day: a rerun replaces that day's scores.
        conn.execute(
            text("""
                DELETE FROM risk.application_scores s
                USING app.applications a
                WHERE a.application_id = s.application_id
                  AND a.application_date = :d
                  AND s.model_version = :v
            """),
            {"d": run_date, "v": MODEL_VERSION},
        )
        out.to_sql("application_scores", conn, schema="risk", if_exists="append", index=False)
        return len(out)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--date", type=date.fromisoformat, default=date.today())
    n = score_day(p.parse_args().date)
    print(f"scored {n} applications")
```

Notes:

- **Inner join:** `build_features` inner-joins `crm.customer_profile`, so an applicant who is not yet a customer gets no row and no score. If first-time applicants are possible, switch to a `LEFT JOIN` or route them to a separate rule.
- **Column alignment:** the `reindex` keeps the feature order and fills dummy columns that do not appear in a given day, which would otherwise raise a shape error.
- **Reruns:** the delete-then-insert keeps one score per application and version, so a failed night can be rerun with `--date`.
- **Schedule:** run it after the nightly profile rebuild so the profile values are fresh.

As with any credit model, make sure every feature is available at prediction time and keep an eye on the score distribution after launch.
