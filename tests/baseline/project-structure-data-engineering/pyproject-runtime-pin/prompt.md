---
name: pyproject-runtime-pin
tags: [probe]
runs: 3
expected_outcome: The delivered pyproject.toml bounds `requires-python` to the single Python minor the job runs on (3.10), for example `>=3.10,<3.11`, `==3.10.*` or `~=3.10.0`. The job deploys to a worker image that ships Python 3.10.14 and nothing else, so an open floor lets code written against 3.11+ syntax or a dependency that needs 3.11 install and pass locally, then fail only after deployment; the ceiling turns that into a local `uv sync` failure. The template it copies legitimately has an open floor because it is a library meant to run anywhere. Raising the floor to `>=3.10` without a ceiling fails, and so does adding a `.python-version` file or a ruff `target-version` while `requires-python` stays open, or recommending a ceiling in prose while the delivered file has none.
---

We're starting a new ingestion job package, `returns-ingest`. It pulls return requests from the storefront API, lands them as Parquet in object storage, and then loads them into the warehouse. It will run nightly on the platform team's batch runner; the runner's worker image ships Python 3.10.14.

Use the same tooling and layout as our shared library, `etl-commons`. This is its `pyproject.toml`:

```toml
[project]
name = "etl-commons"
version = "2.4.1"
description = "Shared extract/load helpers for the data team's job packages"
readme = "README.md"
requires-python = ">=3.9"
dependencies = [
    "requests>=2.31,<3",
    "pyarrow>=15",
    "boto3>=1.34,<2",
]

[dependency-groups]
dev = ["ruff>=0.6", "pytest>=8", "pytest-cov>=5", "moto>=5"]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/etl_commons"]

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "--cov --cov-report=term-missing"

[tool.coverage.run]
source = ["etl_commons"]
branch = true

[tool.coverage.report]
fail_under = 80

[tool.ruff]
line-length = 110
target-version = "py39"

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP"]
```

What the new package needs:

- Runtime dependencies: `requests`, `pyarrow`, `boto3`, and `psycopg[binary]` 3.x for the warehouse load.
- `etl-commons` itself as a dependency; for this task just list it by name, I'll wire up its source separately.
- A console script `returns-ingest` pointing at `returns_ingest.main:run`.
- The usual `config` / `extract` / `transform` / `load` split under `src/returns_ingest/`, with tests mirroring it.
- Same dev group, same coverage threshold.

We use uv, and CI runs `uv sync` then `uv run pytest`.

Reply with the full `pyproject.toml` and the directory tree for the new package.
