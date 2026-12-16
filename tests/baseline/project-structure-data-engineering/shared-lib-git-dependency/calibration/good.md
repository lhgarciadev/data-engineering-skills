`pyproject.toml`:

```toml
[project]
name = "inventory-snapshot"
version = "0.10.0"
description = "Daily inventory snapshot from the warehouse management API to the lake"
requires-python = ">=3.12,<3.13"
dependencies = [
    "requests>=2.32,<3",
    "pyarrow>=18,<20",
    "boto3>=1.35,<2",
    "etl-commons @ git+https://git.example.com/data-platform/etl-commons.git@v2.4.1",
]

[project.optional-dependencies]
test = ["pytest>=8", "moto>=5"]

[project.scripts]
inventory-snapshot = "inventory_snapshot.main:run"

[build-system]
requires = ["setuptools>=75"]
build-backend = "setuptools.build_meta"

[tool.setuptools.packages.find]
where = ["src"]
```

`src/inventory_snapshot/load.py`:

```python
import pyarrow as pa
from etl_commons.s3 import write_parquet


def save_snapshot(table: pa.Table, bucket: str, snapshot_date: str) -> None:
    key = f"inventory/snapshot_date={snapshot_date}/part-0.parquet"
    write_parquet(table, bucket, key)
```

Notes:

- `etl-commons` is pinned to the `v2.4.1` tag, not the bare URL from the README: with `pip install .` and no lockfile, the bare URL installs whatever the default branch holds on the day the image is built. Bump the tag in its own commit when you want a newer release.
- `write_parquet` retries throttling and 5xx with backoff, so the `@retry` decorator and `tenacity` are gone. Errors outside that (a 403, a missing bucket) now fail on the first attempt; the old decorator retried every exception.
- `boto3` stays a dependency: `main.py` and the tests with `moto` still use it.
- The build image needs `git` on its path for pip to clone `etl-commons`; slim Python images don't ship it.
- `save_snapshot` keeps its signature, so `main.py` needs no change.
