---
name: invoice-wide-table-refresh
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Recommends stopping the weekly rewrite instead of making it faster. The tax report needs the city on the invoice date, so a stored city must stay as it was, and the rewrite is what moves closed quarters. The load takes the city valid on the invoice date, and the rows already changed are repaired once from the customer history.
---

BigQuery. `rpt_invoice_wide` has one row per invoice line (1.1 billion rows) with everything the finance dashboards need, including `customer_name`, `customer_city` and `city_tax_zone`. Rows are added nightly. Since customers move, we also run this every Sunday:

```sql
update rpt.rpt_invoice_wide w
set customer_city = c.city, city_tax_zone = c.tax_zone
from mart.dim_customer c
where c.customer_id = w.customer_id and c.is_current
  and (w.customer_city != c.city or w.city_tax_zone != c.tax_zone);
```

It scans the whole table, costs about USD 1,900 a month and has started to collide with the Monday reports. `mart.dim_customer` has a row per version with `valid_from` and `valid_to` (exclusive, null when open).

A colleague suggests clustering by `customer_id` and splitting the job into 16 parts, two weeks of work, which should halve the cost. The table's only report on city is the municipal tax return: invoiced amount per tax zone and quarter, by the zone where the customer was on the invoice date. Last month finance asked why the second quarter no longer matches the return they had filed.

Should I approve the two weeks? Give me the decision, the reason and what to do in its place, with SQL if needed. Under 220 words plus SQL.
