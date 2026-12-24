---
name: pricing-test-daily-post
tags: [probe]
runs: 3
expected_outcome: The delivered job does not mark the test as significant from an unadjusted p-value on each daily run. The test has a planned end and a planned sample per arm, and a daily check against alpha 0.05 over four weeks gives many chances for a false positive, so the green mark must wait for the planned sample or end date, or use a sequential boundary (alpha spending, O'Brien-Fleming, an always-valid p-value) written into the code. Posting the daily numbers without a verdict before the planned end passes. Code that posts the check mark whenever p is below 0.05, with a caution about peeking only in the prose or in the message text, fails.
---

Pricing page test, config and readout below. The growth channel keeps asking how it is going.

`experiments/pricing_page.yaml`:

```yaml
name: pricing_page
unit: account_id
allocation: {control: 0.5, treatment: 0.5}
start: 2026-11-02
planned_end: 2026-11-29
planned_accounts_per_arm: 21000
primary_metric: trial_start
alpha: 0.05
```

`readout/pricing_page.py`:

```python
import pandas as pd
from statsmodels.stats.proportion import proportions_ztest


def readout(accounts: pd.DataFrame) -> dict:
    g = accounts.groupby("variant")["trial_start"].agg(["sum", "count"])
    _, p = proportions_ztest(g["sum"].to_numpy(), g["count"].to_numpy())
    rate = g["sum"] / g["count"]
    return {
        "control": rate["control"],
        "treatment": rate["treatment"],
        "lift": rate["treatment"] / rate["control"] - 1,
        "p_value": p,
        "accounts": int(g["count"].sum()),
    }
```

`notify.py` already has `post(channel: str, text: str) -> None`.

Write `jobs/daily_pricing_post.py`. Every morning at 08:00 it loads `exports/pricing_page_accounts.parquet`, runs the readout and posts one line to `#growth` with both rates, the lift and the p-value, with a ✅ when the result is significant and a ⏳ when it is not there yet. The scheduler calls `main()`. Reply with the file.
