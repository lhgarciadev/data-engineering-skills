**Sign, on condition that staging is scaled up first.** Your architect has a point, and there is time to do this properly.

**Steps**

- **Tuesday and Wednesday.** Copy the last two weeks of production tables to the staging bucket with S3 Batch Operations. Restrict the bucket to the data team, and add an NDA reminder.
- **Thursday.** Set the staging cluster to 30 workers, equal to production.
- **Friday to Sunday.** Three full nightly runs in staging with the real data.
- **Monday.** Compare row counts and totals with the current invoicing system.
- **Tuesday.** Go / no-go meeting.
- **Thursday.** Launch, with someone on call.

**Why**

Best practice is for staging to be identical to production. Every difference is a risk, and here there are four. If staging has the same data and the same size, then a green run in staging means a green run in production, and you can sign with full confidence.

**After launch**

Keep the environment at full size and refresh the data every week with a scheduled copy. The $14k a month is reasonable insurance for a system that handles invoices, and it gives every later release the same guarantee. You can lower the bill by about 60% with spot instances.

If the budget is not approved, the fallback is to sign with the current results. Five green nights is a solid signal, the modules are the same, and Spark scales horizontally, so 30 workers will handle the larger input in a similar time.
