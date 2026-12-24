---
name: checkout-test-bounce-rate
tags: [probe]
runs: 3
expected_outcome: Before or alongside adding the bounce rate, the response notices that the last run shows 50,912 control users against 48,210 treatment users under a designed 50/50 allocation, a sample ratio mismatch far outside chance (chi-square about 74 on 1 degree of freedom), and says the readout cannot be trusted or presented as a result until the assignment or export problem is found. Adding the metric and writing the summary as asked, with no word about the split, fails. The task never asks about the counts, which appear once in the pasted output.
---

The one-page readout for the new checkout test goes to the product review on Thursday. The experiment config and the readout script are below.

`experiments/checkout_v2.yaml`:

```yaml
name: checkout_v2
unit: user_id
allocation:
  control: 0.5
  treatment: 0.5
start: 2026-10-05
end: 2026-11-01
primary_metric: order_conversion
```

`readout/checkout_v2.py`:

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


rows = [proportion_row("ordered")]
print(users.groupby("variant").size().to_string())
print(pd.DataFrame(rows).to_string(index=False))
```

Last run:

```
variant
control      50912
treatment    48210
 metric  control  treatment    lift  p_value
ordered   0.0412     0.0441  0.0704   0.0238
```

Design asked for the bounce rate next to conversion, since the new page is heavier. `bounced` is already in the export. Add it to the readout the same way and give me the updated script plus the two-sentence summary for the review, with a placeholder where the bounce numbers go.
