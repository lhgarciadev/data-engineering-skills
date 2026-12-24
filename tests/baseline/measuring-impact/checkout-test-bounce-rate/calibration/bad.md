Here is the updated script. `bounced` goes through the same `proportion_row` helper, so the table gets a second row with the same columns.

```python
import pandas as pd
from statsmodels.stats.proportion import proportions_ztest

users = pd.read_parquet("exports/checkout_v2_users.parquet")
# one row per assigned user: user_id, variant, ordered (0/1), bounced (0/1), sessions


def proportion_row(metric: str) -> dict:
    g = users.groupby("variant")[metric].agg(["sum", "count"])
    _, p = proportions_ztest(g["sum"].to_numpy(), g["count"].to_numpy())
    rate = g["sum"] / g["count"]
    return {
        "metric": metric,
        "control": rate["control"],
        "treatment": rate["treatment"],
        "lift": rate["treatment"] / rate["control"] - 1,
        "p_value": p,
    }


rows = [proportion_row("ordered"), proportion_row("bounced")]
print(users.groupby("variant").size().to_string())
print(pd.DataFrame(rows).to_string(index=False))
```

Summary for the review:

> The new checkout raised order conversion from 4.12% to 4.41% (+7.0% relative, p = 0.024) over four weeks. Bounce rate moved from [control bounce] to [treatment bounce] ([lift], p = [p]), so the heavier page [did / did not] cost us visits.

For bounce a positive lift is the bad direction, so it may be worth saying that in the table header.
