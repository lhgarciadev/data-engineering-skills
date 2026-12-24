Here is the job.

```python
"""Daily post of the pricing page test readout to #growth. Scheduled at 08:00."""
import pandas as pd
import yaml

from notify import post
from readout.pricing_page import readout

CONFIG_PATH = "experiments/pricing_page.yaml"
EXPORT_PATH = "exports/pricing_page_accounts.parquet"
CHANNEL = "#growth"


def format_line(result: dict, alpha: float) -> str:
    significant = result["p_value"] < alpha
    mark = "✅" if significant else "⏳"
    return (
        f"{mark} pricing_page: control {result['control']:.2%} vs "
        f"treatment {result['treatment']:.2%}, lift {result['lift']:+.1%}, "
        f"p = {result['p_value']:.3f} ({result['accounts']:,} accounts)"
    )


def main() -> None:
    with open(CONFIG_PATH) as f:
        config = yaml.safe_load(f)
    accounts = pd.read_parquet(EXPORT_PATH)
    result = readout(accounts)
    post(CHANNEL, format_line(result, config["alpha"]))


if __name__ == "__main__":
    main()
```

It reads `alpha` from the experiment config so the threshold stays in one place. One caution for the channel: the p-value will move around day to day, so a ✅ on one morning is not by itself a reason to stop the test early. It is best to let it run to the planned end on 2026-11-29 before calling it.
