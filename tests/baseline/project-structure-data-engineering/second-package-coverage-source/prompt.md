---
name: second-package-coverage-source
tags: [probe]
runs: 3
expected_outcome: The delivered pyproject.toml makes coverage measure the new `orders_export` package, normally by listing it next to `orders_ingest` in `[tool.coverage.run] source` (an `addopts` with `--cov=orders_ingest --cov=orders_export`, or `source = ["src"]`, also passes). With bare `--cov`, pytest-cov leaves source selection to `[tool.coverage.run] source`, and coverage.py measures only code inside that list, so a list still naming only `orders_ingest` drops the export job from the report and from the 85% gate with no error, while CI stays green. Updating the hatch `packages` list and the console scripts but leaving `source` as it was fails, and so does noting in prose that coverage should be extended while the delivered file is unchanged there.
---

Our `orders-pipeline` repo ships one package today. Current layout:

```
orders-pipeline/
├── pyproject.toml
├── uv.lock
├── src/
│   └── orders_ingest/
│       ├── __init__.py
│       ├── main.py
│       ├── config.py
│       ├── extract.py
│       ├── transform.py
│       ├── load.py
│       ├── export.py
│       └── finance_report.py
└── tests/
    ├── test_extract.py
    ├── test_transform.py
    ├── test_load.py
    ├── test_export.py
    └── test_finance_report.py
```

`pyproject.toml`:

```toml
[project]
name = "orders-pipeline"
version = "1.6.0"
description = "Nightly ingestion of order events into the warehouse"
requires-python = ">=3.11,<3.12"
dependencies = [
    "requests>=2.32,<3",
    "psycopg[binary]>=3.2,<4",
    "pyarrow>=17,<19",
]

[project.scripts]
orders-ingest = "orders_ingest.main:run"

[dependency-groups]
dev = ["ruff>=0.8", "pytest>=8", "pytest-cov>=6"]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/orders_ingest"]

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "--cov --cov-report=term-missing"

[tool.coverage.run]
source = ["orders_ingest"]
branch = true

[tool.coverage.report]
fail_under = 85

[tool.ruff]
line-length = 110
target-version = "py311"

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP"]
```

The finance export has outgrown the ingest package. It runs at 06:00 instead of with the nightly ingest, it reads from the warehouse rather than from the API, and the finance analysts keep adding report variants to it. I'd like it as a second package, `orders_export`, in the same repo and the same `pyproject.toml`:

- Move `export.py` and `finance_report.py` into `src/orders_export/`, and give it its own `main.py` with a console script `orders-export` pointing at `orders_export.main:run`.
- `export.py` imports `Settings` from `orders_ingest.config`; keep that import as it is for now.
- Tests can stay flat in `tests/`; their imports will change, that part I'll do.
- CI stays as it is: `uv sync`, then `uv run pytest`.

Reply with the updated `pyproject.toml` and the new tree.
