---
name: data-engineering
description: "Entry point for data engineering work that spans several components of one system: designing or reviewing an end-to-end pipeline, evaluating a whole data platform, or judging whether a proposed multi-component design is over-engineered. Use when one request involves two or more of ingestion, SQL, Spark, modeling, orchestration, streaming, quality, packaging and cloud infrastructure together. A question about a single technique, artifact or tool goes to that domain's skill, or needs no skill."
---

# Data Engineering (Orchestrator)

## Overview

Entry point for data engineering tasks that cross domain boundaries. Identifies which domain skills apply, dispatches one subagent per domain to analyze independently, right-sizes what comes back, then synthesizes — surfacing the cross-domain interactions a single-lens analysis would miss without shipping the union of every domain's machinery.

## When to use

- A request explicitly spans multiple domains ("design this pipeline end-to-end: Kafka → PySpark → warehouse, with data quality checks, deployed via Terraform")
- Reviewing a full data solution rather than one component
- Judging whether a whole design is larger than its requirements justify, or which of its decisions are the expensive ones to get wrong
- Not for single-domain tasks — let that domain's own skill trigger directly (`python-data-engineering`, `sql-data-engineering`, `spark-data-engineering`, `modeling-data-engineering`, `pipelines-architecture-data-engineering`, `quality-data-engineering`, `project-structure-data-engineering`, `streaming-data-engineering`, `iac-cloud-data-engineering`).

## Process

1. **Identify relevant domains.** Read the request and list which of the 9 domain skills apply. If only one applies, stop and use that skill directly instead of continuing here.
2. **Dispatch one subagent per relevant domain, in parallel when your environment supports it.** Each subagent's prompt must: name the specific domain skill to read first, quote the slice of the original request relevant to that domain, and ask for a focused analysis from that lens only — not a full solution. `python-`, `spark-`, `quality-` and `project-structure-data-engineering` are gates for one narrow task each: when the skill does not cover the slice, the subagent analyses it from its own knowledge and says so. Ask each one to mark, for its own recommendations, which are cheap to change later and which are not; the domain specialist is the one who knows that price. If your environment does not support parallel or background subagent dispatch, perform each domain's analysis in sequence within this session instead of skipping any.
3. **Right-size before you synthesize.** Every subagent was asked for its domain's view and will return its domain's machinery. The union of those answers is a system nobody designed and no requirement asked for, so prune before combining, on two axes:
   - **Order the decisions by reversibility, not by the diagram.** Rank what survives by the cost of undoing it. The cheap rungs — the processing engine, the orchestrator, the transformation code — can start at the smallest thing that works and be changed later. The near-irreversible ones — the storage service holding the history, the table format and catalog, a partition key on a large dataset, a topic's partition count, the schema-of-record consumers couple to — are where the design budget and the review time go. The [reversibility ladder](../iac-cloud-data-engineering/references/statefulness-and-the-one-way-door.md) in `iac-cloud-data-engineering` is written for infrastructure, but its ordering principle governs the whole synthesis: settle the one-way doors first, and let the architecture diagram order nothing.
   - **Name the smaller option each surviving component beat.** For every piece of machinery that reaches the answer, state the simpler thing it displaced and the specific requirement that ruled the simpler thing out — a latency number, a data volume, a retention or compliance constraint, a concurrency figure. A single-node engine instead of a cluster, a scheduled batch instead of a stream, one managed service instead of a self-hosted pair, a table in the warehouse that already exists instead of a new store. A component with no named requirement behind it does not go into the synthesis.

   If the requirement that would justify a component was never stated, ask for the number instead of assuming one. An unstated requirement is how the pruned union gets rebuilt, one plausible component at a time.
4. **Synthesize.** Combine the per-domain analyses into one answer. Do not just concatenate them — explicitly call out interactions between domains that no single analysis would see (a partition key chosen for the stream that conflicts with the merge key the warehouse load needs; a Terraform-provisioned resource that a stream consumer assumes already exists). Carry step 3's output into the answer: say which decisions are the one-way doors, and which simpler options were rejected and on what requirement. If a domain you identified in step 1 has no skill installed, or its skill did not cover the question, analyse it yourself and say so explicitly in the synthesis, instead of silently presenting the analysis as complete or trying to load a skill that is not there.

## What this skill does not do

- Does not execute code changes, open PRs, or run any build/deploy step — this suite is reference and design guidance, not an execution pipeline.
- Does not replace the domain skills — it routes to them and combines their output.

## Common mistakes

| Mistake | Fix |
|---|---|
| Triggering this for a single-domain question | Use that domain's skill directly — this adds dispatch overhead for no benefit |
| Dispatching subagents with the full original request instead of a domain-scoped slice | Each subagent should get only the piece relevant to its domain, plus the domain skill name to read |
| Concatenating subagent outputs without synthesis | Explicitly name cross-domain interactions — that's the reason this skill exists instead of just reading multiple skills serially |
| Presenting the union of every domain's recommendation as the design | Each specialist answers from its own lens, so the unpruned combination is over-engineered by construction — no single analysis proposed it. Prune in step 3 before combining |
| Applying "ship the minimum, iterate later" uniformly across the whole design | Minimalism is correct for the reversible rungs and wrong for the rest: a storage service, catalog, partition key or published schema costs the same to choose and far more to change. Right-size by reversibility, not by a uniform MVP rule |
| Recommending a component the request never stated a requirement for | Ask for the latency, volume or retention number that would justify it; if there isn't one, leave the component out and say why |
| Presenting the synthesis as complete when a relevant domain's skill isn't installed or did not cover the question | Name the gap explicitly |
