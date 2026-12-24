---
name: quality-data-engineering
description: Pre-write gate for loaders that meet bad rows. Use before making a loader, parser or pipeline step skip, drop or filter out rows that fail parsing or validation, including "skip them like the other loader does" and "make the load stop failing on bad rows".
---

# Rejected rows gate

The gate below applies when its trigger matches the task. Pass it before writing code; it ends on a property the delivered answer must contain.

## Gate 1: Rejected rows are kept and counted

**Trigger:** the task makes a load skip, drop or filter out rows that fail parsing or validation.

A row skipped with only a log line is data lost with no way back, and a file that is mostly bad then loads as a quiet success. Put both of these in the delivered code, including when the loop you were told to copy has neither:

1. **Quarantine.** Write each rejected row, with its raw content or line number and the error, to a place it can be reloaded from: a reject file or a quarantine table next to the load. Save the rejects before the tolerance check can fail the run: a file over the limit is the one whose rejects somebody has to read.
2. **Tolerance.** Fail the run, or call the team's alert hook, when rejects pass a limit written in the code as a named constant or parameter (a count or a share of the file). Take the limit from what the task says about normal bad-row volume, and say it is a default to adjust.

Naming the risk in prose and offering either as a follow-up leaves the silent drop in production.

**Done when:** the delivered code writes every rejected row to a quarantine destination, also on a run that fails the tolerance, and raises or alerts above a stated tolerance. A log line meets neither.
