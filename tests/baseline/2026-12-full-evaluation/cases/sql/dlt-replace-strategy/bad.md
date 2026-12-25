**Decision: `staging-optimized`.**

```toml
[destination]
replace_strategy = "staging-optimized"
```

**To Mara:** agreed. It loads into staging first, so readers never see a half-loaded table, and it is close to the speed we have today. There is no downside for us on Postgres. `insert-from-staging` gives the same result but is documented as the slowest option, so there is no reason to pay for it.

**To Teo:** you are right that TRUNCATE is transactional in Postgres, so on a failure the old rows come back and each table is protected. That means Thursday was most likely a connection problem. I will add a retry with three attempts as you suggest, which covers the remaining cases.

After the change, run the pipeline once by hand tonight and check the row counts of the six tables. The views and the foreign key need no action, since the table names stay the same. If the run gets longer than 20 minutes we can go back to the default strategy.
