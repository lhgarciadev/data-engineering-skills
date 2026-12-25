**4. Latency requirement.** `features.demand_signals` must reflect new orders and promotions within 30 seconds of the event at p95, and within 2 minutes at p99. The job already meets both targets in the test environment. Availability target: 99.5% per month.

**6. Recommendation.** Approve the remaining three weeks and the production cluster.

The build is more than 60% complete, the transformations are written and tested, and the remaining work (state recovery, alerting, on-call rota and rollout) is well understood and low risk. Stopping now would write off five weeks of engineering time and leave the business without an up-to-date view of demand.

Having the table continuously current benefits all three consumers. The forecast model will always train on the latest signals, the category team will see the newest numbers when they open the planning deck, and the rebate reconciliation will no longer depend on a load having finished. It also positions us well for future intraday use cases such as dynamic replenishment.

The running cost of 3,100 USD a month is modest compared with the value of better forecasts. We propose a review of cluster sizing after the first quarter in production, once we have real load figures, and to add autoscaling if utilisation stays below 40%.
