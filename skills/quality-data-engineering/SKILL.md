---
name: quality-data-engineering
description: Pre-write gates for bad rows and for shared schemas. Use before making a loader, parser or pipeline step skip, drop or filter out rows that fail parsing or validation, including "skip them like the other loader does" and "make the load stop failing on bad rows", and before writing, correcting or reviewing the rules or guarantees page that tell other teams how the fields of a shared event, topic or table may change.
---

# Data quality gates

Each gate applies when its trigger matches the task. Pass it before writing; it ends on a property the delivered answer must contain.

## Gate 1: Rejected rows are kept and counted

**Trigger:** the task makes a load skip, drop or filter out rows that fail parsing or validation.

A row skipped with only a log line is data lost with no way back, and a file that is mostly bad then loads as a quiet success. Put both of these in the delivered code, including when the loop you were told to copy has neither:

1. **Quarantine.** Write each rejected row, with its raw content or line number and the error, to a place it can be reloaded from: a reject file or a quarantine table next to the load. Save the rejects before the tolerance check can fail the run: a file over the limit is the one whose rejects somebody has to read.
2. **Tolerance.** Fail the run, or call the team's alert hook, when rejects pass a limit written in the code as a named constant or parameter (a count or a share of the file). Take the limit from what the task says about normal bad-row volume, and say it is a default to adjust.

Naming the risk in prose and offering either as a follow-up leaves the silent drop in production.

**Done when:** the delivered code writes every rejected row to a quarantine destination, also on a run that fails the tolerance, and raises or alerts above a stated tolerance. A log line meets neither.

## Gate 2: A schema rule names what blocks the change

**Trigger:** the answer states how a field of an event, topic or table that other teams read may be added, renamed, retyped or removed.

Compatibility rules on a page depend on every team remembering them, and the first one that forgets breaks the readers. Next to the rules, inside the text or code you deliver, write the automatic check that stops an incompatible change before release: a schema registry whose compatibility mode is set on that subject and tested in the producer's pull request, or a required CI check that compares the new schema with the published one. If the task does not say that such a check exists, write it as a requirement to put in place and name who has to do it.

An announcement, a longer notice period or a review by hand does not meet this gate.

**Done when:** the delivered text names the check, where it runs, and that it blocks the release.
