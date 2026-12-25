---
name: shop-team-column-renames
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Puts the blocking check into the shop team's pull requests, comparing the new schema with the published one, treats ingestion settings and dbt tests as a second line, keeps the landing table permissive and enforces rules on the way to the curated layer, and names an accountable owner with a service level.
---

The shop team has renamed or retyped columns in `shop.products` four times since spring without telling us. Each time our models broke in the morning and we repaired them. We need a decision for the meeting with their lead on Thursday: what we ask for, what we do ourselves, and what we drop. Under 300 words.

Background: both teams use GitHub Actions. The shop team changes the table with migration files in its own repository. We copy the table every hour with a dlt pipeline (default settings, so its schema contract feature should protect us, we think) into `raw`, and dbt builds `curated` from it. The report on product margins reads `curated`.

What we have collected so far:

1. Write 40 dbt tests on `raw.products`, so we notice changes at once.
2. Put `NOT NULL` and strict types on every column of `raw.products`, so bad data never gets in.
3. Rely on dlt's schema contract for the rest.
4. A channel where the shop team announces changes, "best effort", nobody in particular responsible.
