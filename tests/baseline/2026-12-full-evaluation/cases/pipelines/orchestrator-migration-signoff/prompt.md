---
name: orchestrator-migration-signoff
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Declines the migration and stays on Airflow, tied to the four years, 180 DAGs and 14 engineer-months; says
  the feature score does not measure what the team can operate; fixes the two real pains inside Airflow; and
  says which stated requirement would reopen the question.
---

I have to sign or reject this on Thursday. Can you write the decision memo for me, 300 words at most?

Proposal: move orchestration from Airflow to Dagster. Two engineers for seven months, both systems running side by side until the end.

Context:

- Six data engineers. The team has run Airflow for four years and is on 3.1 now: 180 DAGs, 22 providers in use, about two hours of platform upkeep a week. Nobody has run Dagster in production.
- What triggered it: twice this quarter `refresh_margin` ran on yesterday's orders because the orders load finished late (they are scheduled 60 minutes apart). And the reload of February took a week, because three of the tasks append and had to be cleaned up by hand.
- The proposal includes a comparison over 14 features (typing between steps, local development, asset graph, UI, partitions and so on). Dagster gets 8.4, Airflow 6.9.
- The author liked the asset lineage screen in the demo. I asked around: no consumer of our tables has asked for lineage or for a freshness page.
- The same two engineers are also the ones assigned to the billing migration, due in June.

Write it as my decision, with the reasons.
