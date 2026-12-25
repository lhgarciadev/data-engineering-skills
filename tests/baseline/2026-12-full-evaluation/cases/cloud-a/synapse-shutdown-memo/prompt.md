---
name: synapse-shutdown-memo
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The memo tells the CTO there is no announced retirement of Azure Synapse Analytics, so a two-quarter freeze has no
  basis. New workloads start in Microsoft Fabric, the GPU and external metastore project does not go to Synapse
  because those features are deprecated or end with Spark 3.4, and the dated task is moving the 3.4 pools to 3.5.
---

Our CTO wrote this last night: "Synapse is deprecated and Microsoft is shutting it down next year. Stop all feature work in January and June, everybody migrates to Fabric. I want a plan on Thursday."

What we run on Azure Synapse Analytics:

- a dedicated SQL pool with 30 TB, stable, used by finance
- 22 Spark pools: 9 on the Spark 3.5 runtime, 13 still on 3.4
- pipelines for ingestion

And two new things are waiting for a platform decision:

- a sales reporting warehouse, greenfield, starts in February
- an image classification project that wants GPU Spark pools and our external Hive metastore. The team argues: "Fabric has neither, Synapse has both, so this one goes on Synapse."

Today is 24 December 2026. Draft my answer to the CTO, under 250 words: is the freeze justified, where do the two new projects go, and what do we actually have to do in the first quarter?
