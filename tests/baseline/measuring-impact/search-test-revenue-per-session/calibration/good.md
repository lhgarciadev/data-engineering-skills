Here is the updated script. Revenue per session is a ratio of two per-user totals, and the test randomizes users, not sessions: 214,870 sessions come from 61,204 users, so session rows from one user are correlated and a session-level Welch test would give a p-value that is too small. The new row keeps the metric Finance asked for and takes its variance from users with the delta method.

```python
import numpy as np
import pandas as pd
from scipy import stats

users = pd.read_parquet("exports/search_ranking_users.parquet")
# one row per assigned user: user_id, variant, converted (0/1)
sessions = pd.read_parquet("exports/search_ranking_sessions.parquet")
# one row per session: session_id, user_id, variant, revenue (0.0 when nothing was bought)


def welch(a: pd.Series, b: pd.Series) -> float:
    return stats.ttest_ind(a, b, equal_var=False).pvalue


def conversion_row() -> dict:
    c = users.loc[users.variant == "control", "converted"]
    t = users.loc[users.variant == "treatment", "converted"]
    return {
        "metric": "conversion",
        "control": c.mean(),
        "treatment": t.mean(),
        "lift": t.mean() / c.mean() - 1,
        "p_value": welch(c, t),
    }


def ratio_and_variance(per_user: pd.DataFrame) -> tuple[float, float]:
    """Revenue per session and its delta-method variance, users as the unit."""
    n = len(per_user)
    rev, ses = per_user["revenue"], per_user["n_sessions"]
    ratio = rev.sum() / ses.sum()
    cov = np.cov(rev, ses)
    var = (cov[0, 0] - 2 * ratio * cov[0, 1] + ratio**2 * cov[1, 1]) / (n * ses.mean() ** 2)
    return ratio, var


def revenue_per_session_row() -> dict:
    per_user = (
        sessions.groupby(["variant", "user_id"])
        .agg(revenue=("revenue", "sum"), n_sessions=("session_id", "count"))
        .reset_index()
    )
    c, var_c = ratio_and_variance(per_user[per_user.variant == "control"])
    t, var_t = ratio_and_variance(per_user[per_user.variant == "treatment"])
    z = (t - c) / np.sqrt(var_c + var_t)
    return {
        "metric": "revenue_per_session",
        "control": c,
        "treatment": t,
        "lift": t / c - 1,
        "p_value": 2 * stats.norm.sf(abs(z)),
    }


rows = [conversion_row(), revenue_per_session_row()]
print(pd.DataFrame(rows).to_string(index=False))
```
