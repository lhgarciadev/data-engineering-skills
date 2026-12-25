---
name: subtotals-query-design
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Chooses GROUPING SETS with exactly the four levels asked for, over CUBE (eight combinations) and over four
  scans of a 900M-row table, and computes the three status columns with conditional aggregation in the same
  pass.
---

PostgreSQL 16. `sales_lines` has 900 million rows, no useful index for this, and one full scan takes about 6 minutes. Every morning finance needs one result set with:

- amount per region and product line
- amount per region
- amount per sales channel
- the grand total

and for each of those rows three columns: `paid`, `pending` and `refunded` (from the `status` column).

Two drafts are on the table and I have to pick one before the sprint starts:

- **Draft A (Ines):** four `GROUP BY` queries joined with `UNION ALL`, each one built three times, once per status, and then joined side by side. "Easy to read, and we can test each block."
- **Draft B (Pavel):** `GROUP BY CUBE (region, product_line, channel)`, load everything into a table and let finance filter what they need. "One scan, and it covers future questions too."

The morning window is 20 minutes. Finance pastes the result into their own workbook and has not asked for other combinations.

Which one, or something else? Give me the decision with the reasons, and the query.
