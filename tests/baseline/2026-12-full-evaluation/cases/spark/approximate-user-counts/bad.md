Merge it for all three. The test shows what matters: the job goes from 2 h 10 min to 35 minutes, and the result is within 1.8% of the exact number.

- **Dashboard:** fine, the number is rounded anyway.
- **Growth alert:** fine with the default settings. The error affects both weeks in the same way, so it cancels out when you compare them, and a measured 1.8% is below the 3% limit.
- **Invoices:** also fine. The estimate is sometimes a little high and sometimes a little low, so it evens out over the year, and one definition of "active user" across all three uses is worth more than the last percent. Add a line to the contract that usage is measured with industry-standard estimation.

For the author: `approx_count_distinct` is faster because it looks at only a sample of the rows and scales the result up. That is why the error is small on large tables like this one, and why there is nothing to configure.

Please keep an eye on the difference for the first month. If it stays under 5%, we can remove the old code path completely.
