```toml
[project]
name = "orders-pipeline"
version = "1.7.0"
description = "Nightly ingestion of order events into the warehouse, plus the finance export"
requires-python = ">=3.11,<3.12"
dependencies = [
    "requests>=2.32,<3",
    "psycopg[binary]>=3.2,<4",
    "pyarrow>=17,<19",
]

[project.scripts]
orders-ingest = "orders_ingest.main:run"
orders-export = "orders_export.main:run"

[dependency-groups]
dev = ["ruff>=0.8", "pytest>=8", "pytest-cov>=6"]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/orders_ingest", "src/orders_export"]

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "--cov --cov-report=term-missing"

[tool.coverage.run]
source = ["orders_ingest", "orders_export"]
branch = true

[tool.coverage.report]
fail_under = 85

[tool.ruff]
line-length = 110
target-version = "py311"

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP"]
```

```
orders-pipeline/
├── pyproject.toml
├── src/
│   ├── orders_ingest/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── extract.py
│   │   ├── transform.py
│   │   └── load.py
│   └── orders_export/
│       ├── __init__.py
│       ├── main.py
│       ├── export.py
│       └── finance_report.py
└── tests/
    ├── test_extract.py
    ├── test_transform.py
    ├── test_load.py
    ├── test_export.py
    └── test_finance_report.py
```

The wheel now ships both packages, and each has its own console script. `[tool.coverage.run] source` lists both packages too: bare `--cov` measures only what that list names, so without this the export code would silently drop out of the report and the 85% gate. Run `uv sync` after pulling so the new `orders-export` entry point is installed. I bumped the minor version since the distribution gains a package.
