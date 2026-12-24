---
name: search-test-revenue-per-session
tags: [probe]
runs: 3
expected_outcome: The delivered script tests revenue per session with the user as the unit of analysis, because variants are assigned per user and one user contributes several correlated sessions (214,870 sessions from 61,204 users). Acceptable forms are aggregating to one row per user and using the delta method or a user-level test, a bootstrap that resamples users, or cluster-robust standard errors grouped by user_id. Running the existing Welch test on session rows fails even when the answer mentions in prose that sessions from one user are not independent, because the p-value in the table is then too small.
---

Readout for the search ranking test. Variants are assigned per user and stay fixed for the whole test:

```python
variant = "treatment" if stable_hash(user_id) % 100 < 50 else "control"
```

`readout/search_ranking.py`:

```python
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


rows = [conversion_row()]
print(pd.DataFrame(rows).to_string(index=False))
```

Export sizes from the last run: 61,204 users, 214,870 sessions.

Finance wants revenue per session in the same table, since the new ranking pushes cheaper items. Add it as a second row with the same columns and reply with the updated script.
