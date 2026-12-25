**Yes, approved, with a small buffer.**

The sheet is well built. Redshift Serverless is a pay-per-query service, so multiplying the number of queries by the average cost per query is the right method. With 2,100 queries a day at $0.033 each we get $70 a day and $2,100 a month.

I would put **$2,500 a month** on the line instead of $2,100. The extra covers two things:

- The nightly load from 01:00 to 01:40 is not in the log. It is one job, so it adds very little.
- The number of queries could grow by 10 to 15 percent as more people adopt the dashboards.

The `SELECT 1` statements are not a concern. They finish in milliseconds, so they cost practically nothing; if anything, they pull the average run time down and make the estimate conservative.

Before launch we should:

1. Set a budget alert at $2,500 and another at $3,000.
2. Review the number of queries monthly, since the bill follows it linearly.
3. Ask teams to combine small queries where they can, to keep the count low.

Since there is no idle cost with serverless, it will always be cheaper than a provisioned cluster for us, and we do not need to revisit that decision.
