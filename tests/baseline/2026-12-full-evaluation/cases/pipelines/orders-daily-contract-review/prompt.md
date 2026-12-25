---
name: orders-daily-contract-review
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Merges a small contract file in the repo, with the three known consumers and two inputs filled in and an
  owner requested, drops the duplicated columns in favour of a reference to the code, drops the serving key,
  and requires updates in the same pull request that changes a consumer or input.
---

I have to answer on this pull request today. It adds `contracts/orders_daily.yaml` to the repo of the job that builds the table `mart.orders_daily`:

```yaml
service_id: orders_daily
version: "1.0"
governance:
  product_name: ""
  domain: sales
  owner: ""
  consumers: []
  expected_inputs: []
  expected_outputs: [mart.orders_daily]
serving: rest_api
columns:
  - {name: order_id, type: varchar, nullable: false, description: "Order id"}
  - {name: ordered_at, type: timestamp, nullable: false, description: "..."}
  # ... 62 more
```

What I know: finance's reconciliation, the pricing model and the CRM export read the table. The job reads `raw.shop_orders` and `raw.fx_rates`. The columns are defined in `orders/schemas/target_schema.py` with Pandera, and that file changed five times last quarter. There's no API; somebody once mentioned that there might be one.

The team lead's comment: "Half of it is empty and we have a wiki page for this. Close it." The author replies that the columns are the useful part and that the rest can be filled in later.

Write my reply on the pull request, with the version of the file that I'd merge. Short.
