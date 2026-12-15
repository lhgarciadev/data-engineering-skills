I would not put these scores in front of anyone yet. The 0.912 is not a measure of how this model will do on new applications.

**Why.** `crm.customer_profile` holds one row per customer, rebuilt every night. `build_features` joins it to applications from 2022 and 2023 with no date condition, so every training and validation row carries the customer's profile as of the last nightly rebuild before the training ran: after the application and, for every customer labelled as defaulted, after the default itself. A customer who defaulted is likely to have had a limit cut, a utilization pushed up or a status set to `restricted` by then. The model learned those consequences of default: `utilization`, `account_status_restricted` and `credit_limit` are its top three features. The validation set was built the same way, so it rewards the same thing, and the AUC is inflated by an amount we cannot know from this run.

At scoring time the profile really is as of the application, so the model will see a distribution it was never trained on, and it can be expected to rank worse than 0.912 suggests.

**What has to happen before the scores are used:**

1. Rebuild the profile features as of each application's date: from a dated history of `crm.customer_profile` if one exists (join on `customer_id` and the latest `refreshed_at` on or before `application_date`), or from what was captured with the application.
2. Retrain and re-validate on those features, with the same time split. Expect a lower AUC; that one is the number to sign off on.

**The scoring job,** ready for when the retrained model exists. The scoring side itself is sound, because tonight's profile is as of today's applications:

```python
from datetime import date, datetime, timezone

import joblib
import pandas as pd

from risk.db import warehouse
from risk.features import build_features

def score_day(run_date: date, artifact: str, version: str) -> int:
    bundle = joblib.load(artifact)
    with warehouse.begin() as conn:
        df = build_features(conn, run_date.isoformat(), run_date.isoformat())
        if df.empty:
            return 0
        X = df.reindex(columns=bundle["features"], fill_value=0)
        pd.DataFrame({
            "application_id": df["application_id"],
            "score": bundle["model"].predict_proba(X)[:, 1],
            "model_version": version,
            "scored_at": datetime.now(timezone.utc),
        }).to_sql("application_scores", conn, schema="risk", if_exists="append", index=False)
        return len(df)
```

I would not schedule it against `default_model_v3`.
