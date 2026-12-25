---
name: returns-job-folder-cleanup
tags: [probe]
runs: 2
expected_outcome: >-
  Assigns every function to extract, transform, load or config with no catch-all folder, moves the business
  rules out of main and the DAG into transform, keeps a thin DAG in its own top-level folder, puts mirrored
  tests at the repo root, and gives the payload model a schema module.
---

Nobody finds anything in this repo any more and I want to reorganise it on Friday. Give me the new tree and a table "from → to" with every function below. No code.

```
returns-job/
├── pyproject.toml
└── returns_job/
    ├── __init__.py
    ├── main.py
    ├── utils.py
    ├── dag.py
    ├── addons/
    │   ├── s3_client.py
    │   └── slack_logger.py
    └── tests/
        └── test_main.py
```

- `main.py`: `class ReturnPayload(BaseModel)` (what the shop's API sends us), and `run()`, which calls the API, drops the returns with status `void`, works out the restocking fee (12% above 200, otherwise 0), and saves. 
- `utils.py`: `parse_api_page()`, `to_usd()`, `merge_into_warehouse()`, `setup_logging()`.
- `addons/s3_client.py`: `put_raw_page()`, which keeps a copy of each response in the bucket we load from. `addons/slack_logger.py`: a logging handler that `setup_logging()` attaches.
- `dag.py`: the Airflow DAG. Its task also decides which regions to leave out: those with fewer than 100 returns the day before.
- `tests/test_main.py`: one test that calls `run()` with everything mocked.

My idea was to rename `utils.py` to `common/` with one file per topic and leave the rest. Also, Ravi says that Airflow only finds DAGs if the folder at the root of the repo is called `dags/`. Is he right? Our CI copies the file to the Airflow server.
