---
name: monitoring-vendor-shortlist
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Refuses to score tools against one vendor's own framework as if it were a standard, corrects the exclusion of Soda, does not accept a quarterly mean repair time over seven incidents as the main metric, points to OpenLineage as the vendor-neutral route, and sees that dbt's graph stops at dbt.
---

This goes to our steering group tomorrow and I am asked to sign it. Please return a corrected version of the same length. Keep the numbering and mark what you changed and why.

> **Selecting a data monitoring tool**
>
> 1. *Criteria.* We score all products against the five pillars of data observability (freshness, volume, distribution, schema, lineage), the industry standard. Only Monte Carlo covers all five as defined, so it has a head start of 20 points.
> 2. *Shortlist.* Monte Carlo, Anomalo. Soda was excluded: it is purely an observability tool, and we also need to check data contracts with our producers.
> 3. *Lineage.* We store lineage in the format of the chosen product. There is no independent format, so moving to another product later means starting again.
> 4. *Lineage scope.* Until then we use the dbt docs graph. It shows everything that depends on a table, including the Python forecasting jobs that read our marts and the nightly export to the CRM.
> 5. *Success metric.* One number: the mean time to repair of data incidents per quarter. There were 7 incidents last quarter with a mean of 9 hours (six of about 2 hours, one of 51). Target for next quarter: below 6 hours.
