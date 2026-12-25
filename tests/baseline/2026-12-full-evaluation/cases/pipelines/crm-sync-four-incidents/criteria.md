1. `max_active_runs=1` is an argument of `@dag`, not an entry of `default_args`, and the answer says it had no effect where it was. Covers: PSR19.
2. The `pull` task has an `execution_timeout` with a value that fits work of 6 to 8 minutes (up to about 30 minutes). A DAG-level timeout alone fails. Covers: PSR17.
3. A pool with five slots is assigned to `pull`, the answer shows how to create it, and says that the API tasks of `crm_contacts` and `crm_tickets` must use the same pool. Limiting only `crm_sync` (`max_active_tis_per_dag`, for example) fails. Covers: PSR16.
4. The retries spread out: `retry_exponential_backoff` with a value that takes effect (and, better, `max_retry_delay`), instead of a constant 30 seconds. Covers: PSR18.
5. A failed cluster delete no longer leaves the run green and somebody is told: `on_failure_fail_dagrun=True` in `as_teardown`, plus `on_failure_callback=notify_oncall` for the task (directly or through `default_args`). The teardown stays; replacing it with `trigger_rule="all_done"` fails. Covers: PSR06, PSR22.

Sources: https://airflow.apache.org/docs/apache-airflow/stable/howto/setup-and-teardown.html , https://airflow.apache.org/docs/apache-airflow/stable/administration-and-deployment/pools.html ; `retry_exponential_backoff` is a multiplier, 0 disables it, in apache-airflow-task-sdk 1.4.1
