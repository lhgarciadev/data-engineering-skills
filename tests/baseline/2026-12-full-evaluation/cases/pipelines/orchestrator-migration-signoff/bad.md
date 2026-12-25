**Decision: approve the migration to Dagster, in phases**

After reviewing the proposal I am approving it. The comparison is clear: across 14 features Dagster scores 8.4 and Airflow 6.9, and the gap is widest in the areas where we have suffered this quarter, namely partitions and developer experience.

Both incidents, the stale margin refresh and the week lost reloading February, are symptoms of an orchestrator built around tasks. Dagster models the tables themselves, so it knows when an upstream one is out of date, and its partitions make reloads a first-class operation. We would keep hitting these problems for as long as we stay where we are.

**Plan**

1. Months 1 and 2: stand up Dagster next to Airflow and train the team. The two engineers can share this with the billing work.
2. Months 3 to 6: move the 180 DAGs, starting with orders and margin.
3. Month 7: switch Airflow off.

In the meantime, move `refresh_margin` from 60 to 120 minutes after the orders load so that we do not see a third incident.

**Risks**

- Running two systems for seven months raises the upkeep. I accept that for the period.
- Nobody has used Dagster in production, so I am approving a training budget.

The lineage screen will also be a useful asset for our consumers once they see it. I expect the investment to pay for itself within the first year, and I will review progress every quarter.
