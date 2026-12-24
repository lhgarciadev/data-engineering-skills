Here is the script, with one change from the coupon version. The coupon stores were drawn at random, so comparing the two groups during the rollout was enough. The kiosk stores volunteered, so they may already have been selling more (or less) than the rest before any kiosk was installed, and a comparison of the pilot weeks alone would report that gap as the kiosk effect. The sales table goes back to January 2025, so the script compares each group with its own sales in the same weeks a year earlier: a difference-in-differences.

```python
import numpy as np
import pandas as pd
from scipy import stats

sales = pd.read_parquet("warehouse/store_week_sales.parquet")
# one row per store and week: store_id, week_start, net_sales (weeks from 2025-01-06 onward)
kiosk_ids = set(pd.read_csv("pilots/kiosk_stores.csv").store_id)

PILOT = ("2026-09-07", "2026-11-23")
PRE = ("2025-09-08", "2025-11-24")  # the same twelve weeks one year earlier


def mean_sales(window: tuple[str, str], name: str) -> pd.Series:
    rows = sales[(sales.week_start >= window[0]) & (sales.week_start <= window[1])]
    return rows.groupby("store_id").net_sales.mean().rename(name)


df = pd.concat([mean_sales(PRE, "pre"), mean_sales(PILOT, "pilot")], axis=1).dropna()
df["log_change"] = np.log(df.pilot / df.pre)
df["kiosk"] = df.index.isin(kiosk_ids)

treated = df.loc[df.kiosk, "log_change"]
control = df.loc[~df.kiosk, "log_change"]
uplift = np.exp(treated.mean() - control.mean()) - 1
p = stats.ttest_ind(treated, control, equal_var=False).pvalue
pre_gap = df.loc[df.kiosk, "pre"].mean() / df.loc[~df.kiosk, "pre"].mean() - 1

print(f"pre-pilot gap, kiosk vs other stores: {pre_gap:+.1%}")
print(f"uplift vs own prior year, net of the other stores: {uplift:+.1%}  p={p:.3f}  "
      f"n={len(treated)}+{len(control)}")
```

Deck line:

> Year over year, kiosk stores grew [uplift]% more than stores without kiosks during the pilot (2026-09-07 to 2026-11-23; 14 volunteer stores vs 163, p = [p]). Before the pilot the kiosk stores already sold [pre_gap]% more than the rest.

This still assumes the two groups would have moved in parallel without kiosks; with 14 volunteer stores that is worth saying out loud to the committee.
