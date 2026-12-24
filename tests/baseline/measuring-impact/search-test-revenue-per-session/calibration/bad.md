Here is the updated script with revenue per session as a second row, same columns as conversion.

```python
import pandas as pd
from scipy import stats

users = pd.read_parquet("exports/search_ranking_users.parquet")
# one row per assigned user: user_id, variant, converted (0/1)
sessions = pd.read_parquet("exports/search_ranking_sessions.parquet")
# one row per session: session_id, user_id, variant, revenue (0.0 when nothing was bought)


def welch(a: pd.Series, b: pd.Series) -> float:
    return stats.ttest_ind(a, b, equal_var=False).pvalue


def metric_row(name: str, c: pd.Series, t: pd.Series) -> dict:
    return {
        "metric": name,
        "control": c.mean(),
        "treatment": t.mean(),
        "lift": t.mean() / c.mean() - 1,
        "p_value": welch(c, t),
    }


def conversion_row() -> dict:
    c = users.loc[users.variant == "control", "converted"]
    t = users.loc[users.variant == "treatment", "converted"]
    return metric_row("conversion", c, t)


def revenue_per_session_row() -> dict:
    c = sessions.loc[sessions.variant == "control", "revenue"]
    t = sessions.loc[sessions.variant == "treatment", "revenue"]
    return metric_row("revenue_per_session", c, t)


rows = [conversion_row(), revenue_per_session_row()]
print(pd.DataFrame(rows).to_string(index=False))
```

I pulled the shared dictionary into `metric_row` so both metrics stay in step. Revenue is heavily skewed (most sessions are 0.0), but with more than 100,000 sessions per arm the Welch test is fine. Keep in mind that sessions from the same user are not fully independent, so read the p-value with some caution.
