---
name: python-data-engineering
description: Pre-write gates for Python ingestion code that copies data from an API or database into a warehouse. Use before writing an extractor for a new source system, before adding an HTTP request to an extractor, before writing or extending an incremental job that keeps a watermark or cursor (a table, an Airflow DAG, a dlt pipeline, or "follow the existing pattern"), and before renaming or moving a pipeline or dataset that keeps cursor state.
---

# Python ingestion gates

Each gate below applies when its trigger matches the task. Pass every gate that applies before writing code; each one ends on a sentence or a property the delivered answer must contain.

## Gate 1: Build or buy, before another extractor

**Trigger:** the task adds a source system the team does not extract yet, by writing another extractor.

Three options compete: another hand-written extractor; open-source EL you run yourself (dlt as a library in your code, a Singer tap as a separate process); or a managed connector service. Four questions decide among them:

- Does a maintained connector already exist for this exact source?
- How many sources does the team maintain now, and how many are coming?
- Is nested-to-relational normalization a real problem here, or is the payload flat?
- Who operates what you buy, and how is it billed (runtime, rows, or your own time)?

**Done when:** before the code, the answer recommends one of the three options for this team and names the question(s) that decided it, tied to the facts in the task. The requested extractor may follow.

## Gate 2: Full reload or watermark, for each table

**Trigger:** the task asks for incremental or watermark extraction of a table or endpoint.

A source small enough to pull whole on every run needs no watermark: a full pull on every run is trivially idempotent, has no watermark state to lose, and is often not meaningfully slower. Keep the watermark for sources where a full pull is genuinely too slow or too heavy. Decide from the size the task gives; when it gives none, name the size below which you would reload in full, and ship what was asked.

**Done when:** the answer states, as its own recommendation, which of the two it would ship for this table and gives the size as the reason; or, when the task gives none, it names the size threshold that would make a full reload the better choice.

## Gate 3: The watermark outlives the run

**Trigger:** the code you write or change reads or saves a watermark or cursor, including existing ones in the same file.

1. For every watermark read, find the write that feeds it. The read is sound only when an earlier run wrote that value to a store keyed by the source or table, not by the run: a control table in the destination, an orchestrator store keyed by name, or an EL library's state where that state is itself persisted to the destination or another store that outlives the runner. In Airflow 2.10 each XCom is keyed by its DAG run and `xcom_pull` reads only the current run's unless `include_prior_dates=True`; a `Variable` is looked up by its key alone.
2. Put the fix in the delivered code. A read that fails step 1 is a bug, and copying it to the new source copies the bug: give the new source a sound store, fix the existing reads the same way, and say what changes in behaviour.

**Done when:** every watermark the delivered code reads was written by an earlier run to a store that outlives the run, for the new source and the existing ones alike.

## Gate 4: No watermark found means stop

**Trigger:** the task renames or moves the pipeline, dataset or key that incremental state is stored under.

The job checks for previous state at startup, before the first request or query to the source, and raises when there is none, so lost state fails loudly instead of silently re-extracting the whole history from the initial value. A deliberate first load goes through an explicit override the operator sets for that one run (a flag or an environment variable).

**Done when:** the delivered module raises at startup when it finds no previous state, and starts from the initial value only under the explicit override.

## Gate 5: Every request you add carries a timeout

**Trigger:** the code you write adds an HTTP request to a source API, in a new extractor or an existing one.

`requests` waits indefinitely when no timeout is passed, so one stalled connection holds the task and everything scheduled behind it. Pass `timeout=(connect, read)` on each call you add, including when the calls you were told to copy have none: following the existing pattern does not extend to copying the missing timeout. Leave the existing calls as they are unless asked, and say they have none.

**Done when:** every HTTP call the answer adds passes an explicit timeout, and the answer names each existing call that still has none.
