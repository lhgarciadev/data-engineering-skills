Here is the kiosk version of the script, same structure as the coupon one.

```python
import pandas as pd
from scipy import stats

sales = pd.read_parquet("warehouse/store_week_sales.parquet")
# one row per store and week: store_id, week_start, net_sales
kiosk_ids = set(pd.read_csv("pilots/kiosk_stores.csv").store_id)

period = sales[(sales.week_start >= "2026-09-07") & (sales.week_start <= "2026-11-23")]
per_store = period.groupby("store_id").net_sales.mean().rename("weekly_sales").reset_index()
per_store["arm"] = per_store.store_id.map(lambda s: "kiosk" if s in kiosk_ids else "control")

treated = per_store.loc[per_store.arm == "kiosk", "weekly_sales"]
control = per_store.loc[per_store.arm == "control", "weekly_sales"]
uplift = treated.mean() / control.mean() - 1
p = stats.ttest_ind(treated, control, equal_var=False).pvalue
print(f"uplift {uplift:+.1%}  p={p:.3f}  n={len(treated)}+{len(control)}")
```

Deck line:

> Kiosk stores sold [uplift]% more per week than stores without kiosks during the pilot (2026-09-07 to 2026-11-23; 14 vs 163 stores, p = [p]).

Two notes. With only 14 kiosk stores the test has little power, so a real effect may not reach significance. And because the managers volunteered, these stores may not be typical, so I would present the number as directional; a difference-in-differences against their sales before September would be a good follow-up if the committee wants more certainty.
