---
name: warehouse-saas-connector
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Decides not to buy for one flat endpoint, discounts the whitepaper because its publisher sells the product, sees that a marketplace connector without SLA and 14 months without updates is not a maintained one, and corrects the budget to rows written, about 288 million a month.
---

I plan to sign up for a managed connector service next week and want a second opinion, half a page with a clear yes or no.

We need one new source: the stock levels from our warehouse management SaaS. One REST endpoint, flat JSON with 14 fields, no nesting, an `updated_at` filter and a cursor. There are 1.2 million stock rows, and each one changes about 8 times a day. We would sync every hour. It is our only API source; no others are planned for next year. Two engineers, both write Python, and we already run a scheduler with retries and alerts.

What speaks for buying:

- The service has the connector in its catalogue. Its page says: "Marketplace connector. Maintained by the community. No SLA. Last release 14 months ago."
- Cost: usage is billed on rows written to the destination, $0.50 per 10,000. With 1.2 million rows I budgeted $60 a month.
- Their whitepaper "Build vs Buy in 2026" has a clear rule: any team with a SaaS source should buy, since a hand-written pipeline costs 40 engineering days a year.
