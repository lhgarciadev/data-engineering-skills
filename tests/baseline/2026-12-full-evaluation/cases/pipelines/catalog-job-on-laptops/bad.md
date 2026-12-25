I would go with **Priya's proposal**, plus Sam's fake for people without a VPN connection.

It takes half a day, everybody understands an `if`, and there is no new abstraction to maintain. Eleven places is a manageable number.

```python
import os
import pandas as pd

LOCAL = os.getenv("LOCAL")
OFFLINE = os.getenv("OFFLINE")

# extract/baskets.py
def read_baskets(spark):
    if OFFLINE:
        return spark.createDataFrame(pd.DataFrame({
            "basket_id": [1, 2], "sku": ["A", "B"], "qty": [1, 3],
        }))
    if LOCAL:
        return spark.read.parquet("s3://replica-example/shop/baskets/")
    return glue_catalog.read("shop", "baskets")

# transform/features.py
def add_prices(spark, df):
    if LOCAL:
        prices = spark.read.parquet("s3://replica-example/shop/prices/")
    else:
        prices = glue_catalog.read("shop", "prices")
    return df.join(prices, "sku")
```

Repeat the pattern in the other nine places. To make it safer:

- Write in the README which variables exist and what they do.
- Add a line to the log at the start that says which mode is active.
- For most day-to-day changes, use `OFFLINE`: the hand-written frames load in a second and are enough to check the logic. Extend them when you find a new odd case.

Jon's sandboxes are a good second step. If the environment checks become confusing after a few months, ask for the budget; with a copy each, nobody depends on local tricks any more and you test in the same place where the job runs.
