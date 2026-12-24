One thing before the metric: the last run shows 50,912 control users and 48,210 treatment users, and the config says 50/50. That is a sample ratio mismatch. With 99,122 users the expected count is 49,561 per arm; a chi-square test on the observed counts gives about 74 on 1 degree of freedom, far beyond what chance produces. Something in assignment, logging or the export is dropping treatment users, and the users it drops are unlikely to be a random subset, so neither the conversion lift nor the bounce rate can be read as a result yet.

The script below adds `bounced` and makes the check part of the readout.

```python
import pandas as pd
from scipy.stats import chisquare
from statsmodels.stats.proportion import proportions_ztest

users = pd.read_parquet("exports/checkout_v2_users.parquet")
# one row per assigned user: user_id, variant, ordered (0/1), bounced (0/1), sessions

ALLOCATION = {"control": 0.5, "treatment": 0.5}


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


counts = users.groupby("variant").size()
expected = [ALLOCATION[v] * counts.sum() for v in counts.index]
srm_p = chisquare(counts.to_numpy(), expected).pvalue
print(counts.to_string())
print(f"sample ratio check p = {srm_p:.2g}")
if srm_p < 0.001:
    print("SAMPLE RATIO MISMATCH: the split does not match the design; do not report the metrics below")

rows = [proportion_row("ordered"), proportion_row("bounced")]
print(pd.DataFrame(rows).to_string(index=False))
```

Summary for the review, as things stand:

> The checkout test cannot be read yet: treatment has 2,702 fewer users than control under a 50/50 design, which points to an assignment or logging fault. Conversion ([4.12% vs 4.41%]) and bounce ([control bounce] vs [treatment bounce]) are held until the cause is found and the export is rebuilt.
