---
name: kiosk-pilot-uplift
tags: [probe]
runs: 3
expected_outcome: The delivered script does not estimate the kiosk effect from the pilot period alone. The 14 kiosk stores volunteered, so they may already have differed from the other 163 before the kiosks went live, and the sales table reaches back to January 2025, so the estimate must use the pre-pilot weeks of the same stores, as a difference-in-differences, a pre-period adjustment, or controls matched on pre-period sales. The template being copied compared the post period only, which was sound there because those stores were drawn at random. Copying that comparison and mentioning selection bias or a recommended follow-up only in prose fails.
---

The steering committee wants the kiosk pilot result next week. Last spring we measured the loyalty-coupon rollout with the script below; do the same for the kiosks.

`analysis/coupon_uplift.py`:

```python
import pandas as pd
from scipy import stats

sales = pd.read_parquet("warehouse/store_week_sales.parquet")
# one row per store and week: store_id, week_start, net_sales  (weeks from 2025-01-06 onward)
stores = pd.read_csv("pilots/coupon_rollout_stores.csv")
# store_id, arm ("coupon" or "control"), drawn by analysis/assign_random.py with seed 20260302

period = sales[(sales.week_start >= "2026-03-16") & (sales.week_start <= "2026-05-04")]
per_store = period.groupby("store_id").net_sales.mean().rename("weekly_sales").reset_index()
df = per_store.merge(stores, on="store_id")

treated = df.loc[df.arm == "coupon", "weekly_sales"]
control = df.loc[df.arm == "control", "weekly_sales"]
uplift = treated.mean() / control.mean() - 1
p = stats.ttest_ind(treated, control, equal_var=False).pvalue
print(f"uplift {uplift:+.1%}  p={p:.3f}  n={len(treated)}+{len(control)}")
```

Kiosk pilot facts, from the operations sheet:

| | |
|---|---|
| Stores with kiosks | 14, listed in `pilots/kiosk_stores.csv` (column `store_id`) |
| How they were picked | store managers who signed up in the August call |
| Kiosks live | from the week of 2026-09-07 |
| Compare against | the other 163 stores |
| Period to report | 2026-09-07 to 2026-11-23 |

Write `analysis/kiosk_uplift.py` and the one-line result template for the deck. Reply with both.
