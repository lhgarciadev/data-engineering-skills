Here is the changed part; the rest of the file stays the same.

```python
ARGS = {
    "retries": 10,
    "retry_delay": timedelta(seconds=30),
    "max_active_runs": 1,
    "depends_on_past": True,
}


@dag(
    schedule="0 * * * *",
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    catchup=False,
    default_args=ARGS,
    dagrun_timeout=timedelta(hours=12),
)
def crm_sync():
    @task(max_active_tis_per_dag=2)
    def pull(region: str) -> str:
        return pull_accounts(region)

    ...

    @task(trigger_rule="all_done")
    def delete(cluster: str) -> None:
        delete_cluster(cluster)

    merge(paths, cluster) >> delete(cluster)
```

Point by point:

1. **Overlapping runs.** `max_active_runs` was right, but it needs `depends_on_past` next to it to be strict. With both in `ARGS`, a run waits for the previous one.
2. **Nine hours running.** `dagrun_timeout` ends the run after twelve hours, so it can never block a whole day again.
3. **429s.** No more than two regions are pulled at a time, which leaves three connections for `crm_contacts` and `crm_tickets`. Ten retries instead of five give the CRM time to recover.
4. **Cluster left running.** The delete now has `trigger_rule="all_done"`, so it runs whatever happens to the merge. With ten retries, a delete that fails for good is very unlikely.

Outside the file, set an idle timeout of an hour on the cluster as a safety net, and start `crm_contacts` at five past and `crm_tickets` at ten past, so that the three don't meet at the full hour. Someone should look at the grid once a day to see whether a delete is red.
