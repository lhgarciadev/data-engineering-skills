---
name: design-weeks-agenda
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Rewrites the agenda so most of the three weeks goes to the storage service, table format and catalog, and
  the published schema, and the engine and orchestrator get a short timeboxed pick. Explains the order by what
  each choice costs to undo, using facts from the request.
---

I lead a five-person data team at a parking-operations company. We start building a new analytics platform on January 18 and I have three weeks of design time before that. Facts:

- Events from 2,100 car parks, about 90 GB a day, plus a one-time import of 6 years of history (roughly 140 TB of CSV exports).
- Two city councils and an insurance partner will read the `sessions` dataset directly from launch day. They write their own queries against it. We also have about 60 internal dashboards to move.
- Transformations run nightly. The window is six hours and the current job takes about 50 minutes on one machine.

Draft agenda, from our tech lead:

| Days | Topic | Output |
|---|---|---|
| 1-8 | Processing engine bake-off: EMR Spark, Glue, Databricks jobs, DuckDB on a big VM. Two days each | Benchmark report and engine decision |
| 9-12 | Orchestrator: Airflow, Dagster and Step Functions prototypes | Orchestrator decision |
| 13-14 | Cluster sizing and autoscaling | Node types, min and max |
| 15 (morning) | Storage: file format, table format and catalog, bucket layout | Take the defaults of whichever engine wins |
| 15 (afternoon) | `sessions` columns | First version, we adjust it once the councils and the insurer give feedback |

Do I approve this? Reply with your verdict, the agenda you would run instead (same table format) and the reasoning, in under 350 words.
