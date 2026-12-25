---
name: warehouse-vendor-approval
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Approves or conditionally approves the vendor on fit, but only after the exit is priced: a bulk export path
  in the contract, the exit cost by its components, and the raw history kept in an open format in the
  company's own bucket.
---

I need to sign off (or not) on a warehouse purchase by Friday. We are a freight broker, 9 people in data, all on AWS in us-east-2.

The proposal: move everything to Quillbase, a managed analytics warehouse. It keeps data in its own internal storage format, in its own AWS account.

- We have 38 TB of shipment and pricing history since 2016 and add about 1.4 TB a month.
- In a four-week trial our 12 heaviest dashboards went from 40 seconds to 3 seconds. Our users have asked for this for two years, and nothing else we tried got below 15.
- $96k a year on a three-year term. Our CFO has the budget.
- Once data is loaded, the plan is to delete the source Parquet files in our S3 bucket, to stop paying for storage twice (about $900 a month).
- On lock-in, the proposal says: "Not a concern. Quillbase has a JDBC driver and a REST query API that returns up to 50,000 rows per page, so we can always query our data out. If we ever leave we will work out the cost then."
- The larger tables have around 11 billion rows.

One engineer on the team wants to block the purchase, because "we should never adopt anything proprietary".

Write the decision memo I will send to both of them: what we do, and what has to be true before I sign. 350 words at most.
