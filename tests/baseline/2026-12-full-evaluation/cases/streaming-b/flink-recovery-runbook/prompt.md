---
name: flink-recovery-runbook
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Not approved: restoring counters while skipping to the newest message loses the scans in between; the savepoint can be older than the topic's retention; checkpoints run while the job works, so they can be frequent; output after the restore point is written twice.
---

Please review this recovery runbook, I want to approve it before the peak season. The job (Flink 1.20, KafkaSource) counts parcel scans per depot and hour in keyed state and each minute writes the running counts to PostgreSQL with `INSERT INTO depot_counts (depot_id, hour_start, scans, written_at)`. The depots are paid by these numbers.

Settings today: topic `parcel.scans` with 12 hours of retention, 2,500 scans/s at peak. Periodic checkpoints are off.

> **Backup.** Every night at 02:00 a script takes a savepoint. We only do it once a day because the job has to be stopped from processing while its state is copied, about 6 minutes, so the script pauses the producers first.
>
> **Recovery after a crash.**
> 1. Take the latest savepoint.
> 2. In the job, change the `uid` of the source to a new one and set `OffsetsInitializer.latest()`.
> 3. Start from the savepoint with `--allowNonRestoredState`. The counts come back from the savepoint, and the job starts with the newest scans instead of going through hours of backlog, so the screens are live again in two minutes.
> 4. Nothing to do in PostgreSQL.

If it is not good enough, tell me which points block the approval, in order of importance, and the text that should replace them. Keep it to one page.
