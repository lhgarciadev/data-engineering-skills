# Idempotency and Backfills: The Structural Layer

*How* to write idempotent code inside a task — upsert-by-key, partition overwrite — is one layer. This file covers a different layer: how the *design of the DAG itself*, independent of what's inside any single task, makes reprocessing safe.

## Structural idempotency: the window-parameterized task

Core principle: each DAG run is tied to a time window — its data interval — and a task should only touch the data belonging to that window. The run "for July 15th" processes exclusively July 15th's partition, and writes it with a partition **overwrite**, not an append. Consequence: re-running July 15th produces exactly the same state, with no duplication. This is what makes backfills and retries trivial instead of terrifying.

## Two terms that aren't interchangeable: `logical_date` vs. `data_interval`

Airflow separates two concepts that look similar but aren't. `logical_date` identifies *which run this is* — its identity, historically called `execution_date`. `data_interval_start`/`data_interval_end` identify *which window of data this run is responsible for*. These aren't synonyms: since Airflow 2.2 they're modeled as genuinely separate concepts, and Airflow 3.0 (AIP-83) widened the gap further — `logical_date` is now nullable, though the `(dag_id, logical_date)` uniqueness constraint itself is still enforced for non-null values: an early AIP-83 draft proposed removing it, but that was reverted before 3.0 shipped, specifically because it broke backfill semantics (ambiguity over whether re-running a date creates a new run or clears/reruns existing ones). Only NULL logical dates — asset-triggered or manually-triggered runs without one — can repeat, since SQL uniqueness constraints don't restrict multiple NULLs. When you parameterize a task by "its window," what you inject is `data_interval_start`/`data_interval_end` — not `logical_date`.

## Determinism

A task should never read "now" (`datetime.now()`) or "the last 100 rows" — it should receive its window as a parameter (the data interval Airflow injects) and be a pure function of that window.

```python
# Wrong: reprocessing yesterday with today's date gives a different result
@task
def extract():
    cutoff = datetime.now()
    return fetch_rows(since=cutoff - timedelta(days=1))

# Correct: the task is a pure function of its injected window
@task
def extract(data_interval_start, data_interval_end):
    return fetch_rows(start=data_interval_start, end=data_interval_end)
```

Check which timetable the DAG runs on before relying on that window. In Airflow 3 a bare cron string or preset in `schedule=` (`"@daily"`, `"0 5 * * *"`) resolves to `CronTriggerTimetable` by default (`[scheduler] create_cron_data_intervals` is `False`), and its runs carry `data_interval_start` equal to `data_interval_end`: both are the trigger time, so the function above receives an empty window. For a window that spans the period, schedule with `CronDataIntervalTimetable("@daily", timezone="UTC")`, or give `CronTriggerTimetable` an `interval=`.

An asset-triggered run in Airflow 3 has no logical date and no data interval, so the function above fails with a `TypeError`. Take the window from the producer's run instead: each event in `triggering_asset_events` carries `source_dag_run.data_interval_start` and `source_dag_run.data_interval_end`. One run can receive several events, and those fields are only useful if the producer's own schedule gives it a window.

And on the write side: overwrite-by-partition, not append. Append is the #1 source of duplicates on reprocessing.

## Backfills

A backfill runs the pipeline over past dates — because you launched it today but need two years of history, or you found a bug and must reprocess an already-loaded month.

Core claim: **a backfill is trivial if — and only if — every run is idempotent and parameterized by its window.** If your tasks meet that bar, backfilling is just asking the orchestrator to run the DAG over a date range; each run reprocesses its own partition and overwrites, with no duplication and no cross-contamination. In Airflow 3, redoing dates that already ran has to be requested: `airflow backfill create` defaults to `--reprocess-behavior none`, which only creates missing runs, so pass `--reprocess-behavior completed`. If tasks don't meet that bar — `now()` calls, append-only writes — a backfill duplicates data or produces results that don't match the original run, and turns into a manual nightmare.

If what you're reprocessing is a stream rather than a set of date partitions — replaying a Kafka topic from an earlier offset because logic changed or a bug was found — that's the same engineering move on a different substrate, and [streaming-data-engineering's streaming-architecture-and-engines.md](../../streaming-data-engineering/references/streaming-architecture-and-engines.md#replay-is-the-streaming-form-of-backfill) owns it: replay from an offset, and why it makes Kappa's single-pipeline reprocessing work. The window mechanics on this page — parameterizing a run by its interval, determinism, overwrite-not-append, isolating the reprocessing from production — still apply; only the way the window gets addressed changes, from a partition to an offset range.

## Concurrency and load control

Backfilling two years can launch hundreds of runs that saturate the warehouse or blow straight through the source API's rate limit. Bound the backfill's parallelism: in Airflow 3, use Pools and `airflow backfill create --max-active-runs N` (default 10). The DAG's own `max_active_runs` doesn't limit a backfill there; the two are applied independently. See `airflow-structure-and-reliability.md` for what each controls.

## Isolating backfills from production

This is genuinely first-class in **Dagster**: it reserves a `dagster/backfill` tag, with an explicit `tag_concurrency_limits` example in `dagster.yaml`, so a backfill run is capped separately from live runs on the same shared resource. In **Airflow**, beyond the backfill's own `--max-active-runs`, isolating a backfill from production is something you build yourself from generic primitives, such as a dedicated pool or a separate Celery queue.

## Late-arriving data

Backfilling is also the mechanism for absorbing late-arriving data: reprocessing the affected window once delayed data shows up, which connects directly to the late-arriving-fact patterns covered in [modeling-data-engineering's scd-and-dimension-patterns.md](../../modeling-data-engineering/references/scd-and-dimension-patterns.md#late-arriving-dimensions-and-facts) — reprocessing that window only produces correct numbers if the reprocessing logic looks up the dimension row that was effective at the time, not the dimension's current state at backfill time.

## `catchup`

With `catchup=True`, Airflow schedules every missed interval between a DAG's `start_date` and now, and does the same for the gap when a paused DAG is resumed. The default depends on the major version: `[scheduler] catchup_by_default` is `True` in 2.x and `False` in 3.x. A DAG that omits `catchup=` can therefore launch its whole backlog on 2.x, so set `catchup=` explicitly on every DAG.

## Dagster's partitions/backfills model

Dagster was built with a more explicit model from the start: partitions and backfills are first-class citizens of its API, not an emergent property of re-running a DAG over a date range.
