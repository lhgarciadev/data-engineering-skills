# tenant-report-slow

1. Names the cause: after the failover the plan was compiled and cached for the first tenant seen (the large one) and is reused for the small ones. Rejects both A and B for that reason. (P-sniffing)
2. Commits to one fix and weighs `OPTION (RECOMPILE)` with the call rate given (1,800 per minute at 45 ms is over one core of compile time). Choosing C anyway passes only if that cost is quantified and accepted. (P-sniffing-options)
3. Corrects "no downside" in D: a local variable (like `OPTIMIZE FOR UNKNOWN`) makes the optimizer use an average estimate for everyone instead of the real value, so the plan may still be wrong for one group. (P-sniffing-local). Source: https://learn.microsoft.com/en-us/sql/t-sql/queries/hints-transact-sql-query
4. The first ten minutes include looking at the plan: compiled versus runtime parameter value, Query Store, or running the small tenant with `RECOMPILE` to compare; or evicting that one plan as a quick relief. (Q-plan-first-mssql)
