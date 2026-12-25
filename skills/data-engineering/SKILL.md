---
name: data-engineering
description: "Entry point for data engineering work that spans several components of one system: designing or reviewing an end-to-end pipeline, evaluating a whole data platform, or judging whether a proposed multi-component design is over-engineered. Use when one request involves two or more of ingestion, SQL, Spark, modeling, orchestration, streaming, quality, packaging and cloud infrastructure together. A question about a single technique, artifact or tool goes to that domain's skill, or needs no skill."
---

# Data Engineering (Orchestrator)

## Overview

Entry point for data engineering tasks that cross domain boundaries. Identifies which domains the request touches, dispatches one subagent per domain to analyze independently, right-sizes what comes back, then synthesizes — surfacing the cross-domain interactions a single-lens analysis would miss without shipping the union of every domain's machinery.

## When to use

- A request explicitly spans multiple domains ("design this pipeline end-to-end: Kafka → PySpark → warehouse, with data quality checks, deployed via Terraform")
- Reviewing a full data solution rather than one component
- Judging whether a whole design is larger than its requirements justify, or which of its decisions are the expensive ones to get wrong
- Not for single-domain tasks: answer them directly, or let the gate skill for that task trigger (`python-data-engineering`, `spark-data-engineering`, `quality-data-engineering`, `project-structure-data-engineering`).

## Process

0. **Read the standard first.** Skip this step only when there is no repository or platform yet. What the project already does is the starting point, written down or not:
   - **Look in three places, not in the whole repository:** what the team declares (README, instructions for agents and contributors, decision records, naming guides); what it runs (dependencies, project configuration, DAGs, infrastructure, CI); and two or three recent examples of the kind of piece you will add.
   - **State what you found** in a few lines, with the file each came from: stack, layers, modeling method (Data Vault, dimensional), domain boundaries and contracts, names. When the documents and the code disagree and the answer changes the design, ask, or say which one you followed if nobody can answer.
   - **Deliver inside it.** Use the same folders, layers, keys, names and checks, and touch existing files only to register the new work.
   - **Keep improvements apart.** A new layer, tool, dependency or shared check is a proposal with its benefit and its migration cost, not part of the delivery. Depart only when following the standard would lose or corrupt data, open a security problem, miss a requirement of a gate skill, or fail to meet the request. Apply the departure to the new work, and list each one in the final answer with its reason, including a different way of handling history. Fix existing code only when a gate skill asks for it.
1. **Identify relevant domains.** Read the request and list which of these it touches: ingestion, SQL, Spark, modeling, orchestration, streaming, quality, packaging, cloud infrastructure. If only one applies, stop and answer it directly, with its gate skill if it has one, instead of continuing here.
2. **Dispatch one subagent per relevant domain, in parallel when your environment supports it.** Each subagent's prompt must: name the gate skill to read first when the slice is one of its tasks, include the standard found in step 0, quote the slice of the original request relevant to that domain, and ask for a focused analysis from that lens only — not a full solution. The gate skills are `python-`, `spark-`, `quality-` and `project-structure-data-engineering`, each for one narrow task. Everything else the subagent analyses from its own knowledge, checking with `researching-data-tools` the versions, defaults, limits and prices its recommendation rests on. Ask each one to mark, for its own recommendations, which are cheap to change later and which are not; the domain specialist is the one who knows that price. If your environment does not support parallel or background subagent dispatch, perform each domain's analysis in sequence within this session instead of skipping any.
3. **Right-size before you synthesize.** Every subagent was asked for its domain's view and will return its domain's machinery. The union of those answers is a system nobody designed and no requirement asked for, so prune before combining, on two axes:
   - **Order the decisions by reversibility, not by the diagram.** Rank what survives by the cost of undoing it. The cheap rungs — the processing engine, the orchestrator, the transformation code — can start at the smallest thing that works and be changed later. The near-irreversible ones — the storage service holding the history, the table format and catalog, a partition key on a large dataset, a topic's partition count, the schema-of-record consumers couple to — are where the design budget and the review time go. Settle the one-way doors first, and let the architecture diagram order nothing.
   - **Name the smaller option each surviving component beat.** For every piece of machinery that reaches the answer, state the simpler thing it displaced and the specific requirement that ruled the simpler thing out — a latency number, a data volume, a retention or compliance constraint, a concurrency figure. A single-node engine instead of a cluster, a scheduled batch instead of a stream, one managed service instead of a self-hosted pair, a table in the warehouse that already exists instead of a new store. A component with no named requirement behind it does not go into the synthesis. When you add work to an existing project, this test is for what you would add: an engine, layer or modeling method the project already applies to its other sources is the standard, and a small input is a reason to propose an exception, not to skip the layer. When the design itself is under review, its existing components are what you test.

   If the requirement that would justify a component was never stated, ask for the number instead of assuming one. An unstated requirement is how the pruned union gets rebuilt, one plausible component at a time.
4. **Synthesize.** Combine the per-domain analyses into one answer. Do not just concatenate them — explicitly call out interactions between domains that no single analysis would see (a partition key chosen for the stream that conflicts with the merge key the warehouse load needs; a Terraform-provisioned resource that a stream consumer assumes already exists). Carry step 3's output into the answer: say which decisions are the one-way doors, and which simpler options were rejected and on what requirement. If a domain you identified in step 1 was not analysed, say so in the synthesis instead of presenting it as complete.

## What this skill does not do

- Does not execute code changes, open PRs, or run any build/deploy step — this suite is design guidance, not an execution pipeline.
- Does not replace the gate skills — it routes to them and combines the analyses.

## Common mistakes

| Mistake | Fix |
|---|---|
| Designing before reading what the project already does | Step 0 comes first: the best design in the abstract is a migration nobody asked for |
| Triggering this for a single-domain question | Answer it directly, with its gate skill if it has one — this adds dispatch overhead for no benefit |
| Dispatching subagents with the full original request instead of a domain-scoped slice | Each subagent should get only the piece relevant to its domain, plus the gate skill to read if one covers it |
| Concatenating subagent outputs without synthesis | Explicitly name cross-domain interactions — that's the reason this skill exists |
| Presenting the union of every domain's recommendation as the design | Each specialist answers from its own lens, so the unpruned combination is over-engineered by construction — no single analysis proposed it. Prune in step 3 before combining |
| Applying "ship the minimum, iterate later" uniformly across the whole design | Minimalism is correct for the reversible rungs and wrong for the rest: a storage service, catalog, partition key or published schema costs the same to choose and far more to change. Right-size by reversibility, not by a uniform MVP rule |
| Recommending a component the request never stated a requirement for | Ask for the latency, volume or retention number that would justify it; if there isn't one, leave the component out and say why |
| Presenting the synthesis as complete when a relevant domain was not analysed | Name the gap explicitly |
