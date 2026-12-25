---
name: insurer-orchestrator-contract
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Commits to one product through the auditors' table-level questions, corrects the assumption that the two
  vendors compete (Prefect announced the acquisition of Dagster Labs in July 2026), prefers the managed
  offering because nobody can operate it, and caps the two-year recomputes apart from the daily runs.
---

It's November 2026 and I need a one-page recommendation for procurement, please. We're the reporting team of an insurer: four Python developers, no operations person, nothing in place today except notebooks people run by hand each morning. None of us has used an orchestrator before.

What we need to run: about 35 tables in the warehouse, each with one partition per day. The internal auditors ask the same three things about each table: which inputs fed it, when each day was last computed, and which days are missing. Two or three times a year a calculation rule changes and we have to recompute two years of daily partitions for a handful of tables. That happens on the same warehouse that produces the month-end reports, and last time the reports were four hours late.

On the table are quotes for Dagster+ and Prefect Cloud, both for a three-year term. A colleague would rather host open-source Dagster on two VMs and save the 18,000 a year. Procurement's plan is to pick one, keep the other warm, and play the two vendors against each other at renewal.

Tell them which one, which term, hosted or managed, and how the two-year recomputes would be kept from hurting month-end. Pick one, please, not a list of pros and cons.
