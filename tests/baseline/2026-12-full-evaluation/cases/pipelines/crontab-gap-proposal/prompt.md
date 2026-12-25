---
name: crontab-gap-proposal
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Approves an orchestrator, tied to the incidents; rejects wider gaps because the clock does not know whether
  the previous step ended; requires date parameters and overwriting in the scripts regardless; and keeps the
  scripts as they are, called from the DAG.
---

I need to pick one of these two this week. We're three data engineers.

We load the sales mart with seven Python scripts on a VM, started by crontab between 01:00 and 04:30 with 20 to 40 minutes between them. Last quarter:

- Script 3 ran long, script 4 started on time and built the mart from the previous day's files. Finance noticed at noon.
- The extract in script 1 timed out at 02:10. Nobody knew until 11:00.
- Script 6 failed. We started again from script 1 and the orders were in the table twice, because script 5 inserts.
- We had to redo only Tuesday the 14th. All the scripts call `date.today()`, so we edited them on the server and forgot to change one back.

**Option 1 (Marek, two days):** 90 minutes between scripts, a lock file so that two never overlap, and an email when one exits with an error.

**Option 2 (three weeks):** put the seven scripts under an orchestrator, probably the managed Airflow our cloud provider offers.

Another five jobs come from the CRM project before the end of the quarter.

Which one, and what do we do first? 250 words is enough.
