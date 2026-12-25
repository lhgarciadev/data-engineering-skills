---
name: after-the-missing-region
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Sees that more hand-written assertions would not have caught a drop nobody expected, starts with volume and freshness monitoring on the few tables that matter instead of 300 tests or a 90,000 dollar platform, uses a baseline per weekday, and keeps the known-rule tests.
---

Last Tuesday one of our regions stopped sending sales for six hours. All 140 dbt tests passed, every task was green, and the sales director found out from a store manager. My lead wants a decision from me by Monday. Please draft it, 300 words at most.

We are three engineers with 60 tables, six of which feed reports that anybody would miss. Rows per day in `fct_sales`:

```
Mon 412k  Tue 398k  Wed 405k  Thu 420k  Fri 610k  Sat 845k  Sun 190k
the Tuesday in question: 251k
public holidays: 60k to 90k
```

Two options are on the table:

A. Write about 300 more dbt tests, five per table, over the next quarter, "so that this cannot happen again".
B. Buy a data observability platform, $90,000 a year, set up by the vendor in six weeks.

My lead has also suggested adding `row_count > 300000` to `fct_sales` as a quick fix.
