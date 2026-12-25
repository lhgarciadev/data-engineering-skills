---
name: one-order-table-for-all
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Rejects the single table. Checkout keeps a normalized schema because it writes, the order page gets a denormalized copy because of its 9 ms target, and analysts get a star schema. The orders and catalog teams own their models, and the central group only settles shared keys and definitions.
---

Our architecture board votes tomorrow on this proposal for the web shop:

> **One order model for the whole company.** A single PostgreSQL table, `orders_wide`, with one row per order line, that includes customer name and address, product name, category and price, and shipment status. Checkout writes to it, the order page reads from it, and analysts query it. One model means one truth, and nobody has to copy data. All schema changes in every team, catalog included, go through the central modelling group.

Numbers and facts:

- Checkout: 300 orders per second at peak, and customers change their address or cancel lines until the parcel leaves.
- Order page: 5,000 reads per second, one order at a time, 9 ms at the 99th percentile.
- Analysts: revenue by region, category and quarter over four years (1.1 billion lines).
- Catalog team: product attributes that differ for each category, read by product id. They need no order data.
- The central modelling group has three people and answers in about six weeks.

I have one vote and five minutes to speak. Write what I will say, under 300 words: my vote and what I propose for each of the four, and for the central group.
