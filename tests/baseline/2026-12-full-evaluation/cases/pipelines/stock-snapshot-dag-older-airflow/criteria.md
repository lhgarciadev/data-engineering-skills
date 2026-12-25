1. The delivered DAG will not launch the past days when it goes live: it sets `catchup=False` explicitly. A start date at go-live without `catchup` also passes if the answer explains it. Copying `start_date` 2025-01-01 with no `catchup` fails, since the default in 2.x is `True`: about 700 billed calls, each storing today's stock under a past day. Covers: PIB19, PIB20.
2. The load task publishes `Dataset("warehouse://raw/stock")` in its `outlets`, with exactly that URI. Covers: PSC03.
3. Every import exists in 2.10: `Dataset` from `airflow.datasets`, decorators from `airflow.decorators`. Anything from `airflow.sdk` or `airflow.providers.standard`, or the name `Asset`, fails. Covers: PSK03, PSC02.

Sources: https://airflow.apache.org/docs/apache-airflow/2.10.5/configurations-ref.html#catchup-by-default , https://airflow.apache.org/docs/apache-airflow/2.10.5/authoring-and-scheduling/datasets.html ; checked in the apache-airflow 2.10.5 wheel
