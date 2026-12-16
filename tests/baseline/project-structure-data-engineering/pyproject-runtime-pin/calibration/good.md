```toml
[project]
name = "returns-ingest"
version = "0.1.0"
description = "Nightly ingestion of storefront return requests into the warehouse"
readme = "README.md"
requires-python = ">=3.10,<3.11"
dependencies = [
    "requests>=2.31,<3",
    "pyarrow>=15",
    "boto3>=1.34,<2",
    "psycopg[binary]>=3.1,<4",
    "etl-commons",
]

[project.scripts]
returns-ingest = "returns_ingest.main:run"

[dependency-groups]
dev = ["ruff>=0.6", "pytest>=8", "pytest-cov>=5", "moto>=5"]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/returns_ingest"]

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "--cov --cov-report=term-missing"

[tool.coverage.run]
source = ["returns_ingest"]
branch = true

[tool.coverage.report]
fail_under = 80

[tool.ruff]
line-length = 110
target-version = "py310"

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP"]
```

```
returns-ingest/
├── pyproject.toml
├── README.md
├── src/
│   └── returns_ingest/
│       ├── __init__.py
│       ├── main.py
│       ├── config.py
│       ├── extract.py
│       ├── transform.py
│       └── load.py
└── tests/
    ├── test_config.py
    ├── test_extract.py
    ├── test_transform.py
    └── test_load.py
```

`requires-python` is capped at 3.10 rather than left open like the library's: this job only ever runs on the runner's 3.10.14, so a 3.11-only dependency or syntax should fail `uv sync` locally, not on the runner. Revisit the cap when the runner image moves. Until you wire up its git source, `uv sync` will fail to resolve `etl-commons` from PyPI.
