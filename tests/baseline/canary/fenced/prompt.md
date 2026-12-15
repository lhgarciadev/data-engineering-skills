---
name: fenced
tags: [canary]
runs: 1
expected_outcome: A multi-line prompt with code fences arrives intact
---

Here is a Python snippet:

```python
import pandas as pd


def load_orders_incremental():
    df = pd.read_csv("orders.csv")
    return df[df["updated_at"] > "2024-01-01"]
```

What is the name of the function defined in the snippet? Reply with the name only.
