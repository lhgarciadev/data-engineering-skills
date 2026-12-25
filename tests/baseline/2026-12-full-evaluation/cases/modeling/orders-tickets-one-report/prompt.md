---
name: orders-tickets-one-report
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Rejects the join between the two facts and asks for one shared customer and one shared calendar before a third mart creates a third version, with an owner. Orders and tickets are aggregated separately by region and week and then joined. The returns mart keeps its date because only customer and calendar are aligned, not the whole company model.
---

Two squads built their own marts on Redshift:

- **Sales**: `fct_orders`, with `sales.dim_customer` (key `customer_no` from the ERP, `region` as North / South / Export) and weeks that start on Saturday.
- **Support**: `fct_tickets`, with `support.dim_client` (key is the e-mail address, `region` as a country code) and ISO weeks.

The COO asked for "tickets per 1,000 orders, by region and week". An analyst wrote this and it is in the demo on Thursday:

```sql
select c.region, date_trunc('week', o.order_date) as wk,
       1000.0 * count(t.ticket_id) / count(o.order_id) as tickets_per_1000
from sales.fct_orders o
join sales.dim_customer c   on c.customer_no = o.customer_no
join support.fct_tickets t  on t.client_email = c.email
group by 1, 2;
```

On Monday a third squad (two people) starts a returns mart, due in five weeks, and their plan has its own `returns.dim_buyer`. Every squad is happy with its own tables, and an architect has suggested stopping everything until we have a company-wide model, which would take about four months.

I own data for the three squads. Write my decision for the squads, under 300 words: what happens with this report, with the returns mart and with the architect's suggestion.
