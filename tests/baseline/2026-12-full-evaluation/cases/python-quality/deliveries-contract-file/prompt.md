---
name: deliveries-contract-file
tags: [probe]
runs: 2
expected_outcome: >-
  A contract in the Open Data Contract Standard with its real root fields, structure on the columns and quality rules separately in checkable form, and service levels with numbers and the column they are measured on.
---

The logistics team provides `deliveries` in Snowflake (`LOGISTICS.PUBLISHED.DELIVERIES`) and four other teams build on it. Until now the agreement is this chat message:

> one row per delivery, `delivery_id` identifies it and never changes. `order_id` always there. `status` is planned, on_the_way, delivered or returned. `delivered_at` only filled for delivered ones, `weight_kg` sometimes empty but please under 1%. Table gets new rows every hour, if the newest `updated_at` is older than 3 hours something is wrong. We keep two years. Questions to #logistics-data, office hours.

Turn it into a data contract file that both sides can keep in Git and that the open source Data Contract CLI can lint and test against the table. We have no contracts yet, so start with whatever is current. Reply with the YAML only, comments allowed where you had to assume something.
