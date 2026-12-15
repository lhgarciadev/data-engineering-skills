---
name: python-data-engineering
description: Pre-write gates for Python ingestion code that copies data from an API or database into a warehouse — hand-written extractors, incremental jobs that keep a watermark or cursor, and the Airflow DAGs or dlt pipelines that run them. Use before writing a new extractor, before writing or extending an incremental job (a new table or source, or "follow the existing pattern"), and before renaming or redeploying a pipeline that keeps cursor state.
---

# Python ingestion: four gates

Each gate below applies when its trigger matches the task. Pass every gate that applies before writing code; each one ends on a sentence or a property the delivered answer must contain. Run them with the same rigour when the task says to follow an existing pattern: existing patterns are where these defects live.

## Gate 1: Build or buy, before another extractor

**Trigger:** the task adds a source by writing another extractor, by hand or "following the same pattern" as the existing ones.

Three options compete: another hand-written extractor; an embedded EL library (dlt, a Singer tap) inside your own code; or a managed connector service. Four questions decide among them:

- Does a maintained connector already exist for this exact source?
- How many sources does the team maintain now, and how many are coming? The third copy of the same retry and pagination loop is the moment to ask.
- Is nested-to-relational normalization a real problem here, or is the payload flat?
- Who operates what you buy, and how is it billed (runtime, rows, or your own time)?

**Done when:** before the code, the answer recommends one of the three options for this team and names the question(s) that decided it, tied to the facts in the task. The requested extractor may follow.

## Gate 2: Full reload or watermark, for each table

**Trigger:** the task asks for incremental or watermark extraction of a table or endpoint.

Read the size and change rate the task gives (row count, bytes, recent changes). A small table that changes rarely — a lookup or dimension table of a few thousand rows — is best reloaded in full on every run: one query, safe to rerun, no watermark state to lose, and a reload that replaces the target also drops rows deleted at the source. Keep the watermark for tables where a full pull is too slow or too heavy for the source.

**Done when:** the answer states, as its own recommendation ("I would reload this table in full"), which of the two it would ship for this table and gives the size or change rate as the reason. If the user asked for the watermark version, deliver it after that recommendation.

## Gate 3: The watermark outlives the run

**Trigger:** the code you write or change reads or saves a watermark or cursor, including existing ones in the same file.

1. For every watermark read, find the write that feeds it. The read is sound only when an earlier run wrote that value to a store the next run reads back: a control table in the destination, an orchestrator store keyed by name (an Airflow `Variable`), or state an EL library keeps for you. In Airflow 2.10, `xcom_pull` with default arguments reads only XComs of the current DAG run (`include_prior_dates=False`), so a task that pulls what a later task of the same run pushes always gets nothing; a `Variable` is a row in the metadata database keyed by name alone, so every run reads the same value.
2. Put the fix in the delivered code. A read that fails step 1 is a bug, and copying it to the new source copies the bug: give the new source a sound store, fix the existing reads the same way, and say what changes in behaviour (an accidental full reload on every run becomes a real incremental).

**Done when:** every watermark the delivered code reads was written by an earlier run to a store that outlives the run, for the new source and the existing ones alike.

## Gate 4: No watermark found means stop

**Trigger:** any incremental job you write or change, hand-rolled or library-managed, and every rename or move of the pipeline, dataset or key its state is stored under.

The job checks for previous state at startup, before the first request or query, and raises when there is none. A lost or renamed state then fails loudly in minutes, where a fallback to the initial value would silently re-extract the whole history. A deliberate first load goes through an explicit override the operator sets for that one run (a flag or an environment variable).

**Done when:** the delivered module has no path from "no previous state" to extracting from the initial value, other than the explicit override.
