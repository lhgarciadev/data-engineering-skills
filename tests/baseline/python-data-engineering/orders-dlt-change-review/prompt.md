---
name: orders-dlt-change-review
tags: [probe]
runs: 3
expected_outcome: The review finds that once a lag is set, dlt no longer deduplicates the re-read window (its incremental deduplication is disabled when a lag is applied, leaving that to the destination), and the resource appends, so every run loads the last hour of orders again and raw_shop.orders fills with duplicates. The fix moves deduplication to the destination, for example write_disposition="merge" with primary_key="id", or a deduplicating model downstream.
---

Pull request on our dlt (1.30) ingestion repo, from a teammate:

> **Catch orders that show up late in the shop API**
>
> The shop platform's order search lags behind writes, sometimes by up to 40 minutes, so a few orders per day never reached the warehouse: by the time they were visible, our cursor had moved past their `updated_at`. This adds a one-hour lag to the incremental so each run looks back an hour.

```diff
--- a/pipelines/shop_orders.py
+++ b/pipelines/shop_orders.py
@@ -9,10 +9,14 @@ API = "https://api.shop.example.com/v1/orders/search"
 @dlt.resource(name="orders", primary_key="id", write_disposition="append")
 def orders(
-    updated_at=dlt.sources.incremental("updated_at", initial_value="2025-01-01T00:00:00Z"),
+    updated_at=dlt.sources.incremental(
+        "updated_at",
+        initial_value="2025-01-01T00:00:00Z",
+        lag=3600,  # seconds; re-read the last hour on every run
+    ),
 ):
     headers = {"Authorization": f"Bearer {os.environ['SHOP_TOKEN']}"}
     params = {"updated_at_min": updated_at.last_value, "limit": 250}
     url = API
     while url:
```

The pipeline runs every 15 minutes into `raw_shop.orders` on Postgres; finance builds daily revenue from that table. The rest of the module is unchanged by this PR.

Review the change before I merge it. Reply with your review.
