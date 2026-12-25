---
name: wide-table-for-everyone
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Keeps the star as the base because analysts keep asking new questions, allows a wide table built from it only for the fixed dashboard, and rejects one wide table for the churn model because Databricks documents separate feature tables joined through FeatureLookup. Names the real costs: a product rename rewrites millions of order lines, and storage grows.
---

We run a star on Databricks: `fct_order_lines` (3.2 billion rows, 420 GB) and dimensions for product (60,000 rows), customer, store, campaign and date. My tech lead wants to replace all of it with one table, `sales_wide`, 240 columns, one row per order line:

> - No more joins, for anybody.
> - The data is columnar, so repeated text compresses to nothing. Storage is not an issue.
> - One table serves all three groups of users.
> - Databricks recommends one wide table for machine learning features, so data science gets what they need.

The users:

- 45 analysts. Their questions change every week, and they often bring in a new attribute or a second fact (returns, stock).
- One operations dashboard. Same four charts for two years, always filtered by store and day, refreshed every ten minutes.
- Data science, for a churn model. They use order history, support tickets and app activity per customer, each refreshed at its own pace.

One more thing: merchandising renames about 200 products a week, and every report must show the current name.

The lead wants my yes today, and the star would be deleted next month. Write my answer with a decision for each group of users, under 320 words.
