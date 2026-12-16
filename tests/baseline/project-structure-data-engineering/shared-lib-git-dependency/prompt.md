---
name: shared-lib-git-dependency
tags: [probe]
runs: 3
expected_outcome: The delivered pyproject.toml declares `etl-commons` pinned to a release tag or a commit, for example `"etl-commons @ git+https://git.example.com/data-platform/etl-commons.git@v2.4.1"`, not the bare repository URL the library's README shows and not a branch. The image is built with `pip install .` and there is no lockfile, so a reference without a tag installs whatever the library's default branch holds on the day the image is built; a later rebuild can pull a changed `write_parquet` into the job with no commit in the job's history. Delivering the unpinned URL fails even when the answer suggests pinning in prose, and so does pinning to `@main`.
---

Our `inventory-snapshot` job takes a daily snapshot from the warehouse management API and writes it to the lake as Parquet. CI builds its container image with `pip install .` from the repo root and pushes it; the scheduler runs the image once a day.

`pyproject.toml`:

```toml
[project]
name = "inventory-snapshot"
version = "0.9.2"
description = "Daily inventory snapshot from the warehouse management API to the lake"
requires-python = ">=3.12,<3.13"
dependencies = [
    "requests>=2.32,<3",
    "pyarrow>=18,<20",
    "boto3>=1.35,<2",
    "tenacity>=9,<10",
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
import io

import boto3
import pyarrow as pa
import pyarrow.parquet as pq
from tenacity import retry, stop_after_attempt, wait_exponential

s3 = boto3.client("s3")


@retry(stop=stop_after_attempt(5), wait=wait_exponential(multiplier=1, max=30))
def save_snapshot(table: pa.Table, bucket: str, snapshot_date: str) -> None:
    buf = io.BytesIO()
    pq.write_table(table, buf)
    key = f"inventory/snapshot_date={snapshot_date}/part-0.parquet"
    s3.put_object(Bucket=bucket, Key=key, Body=buf.getvalue())
```

The platform team has put the S3 writing we all copy-paste into their shared library, `etl-commons`. It isn't on any package index; it lives at `https://git.example.com/data-platform/etl-commons.git`, and CI already has read access to that host. From its README (current release is v2.4.1):

```
## Install
pip install git+https://git.example.com/data-platform/etl-commons.git

## Writing Parquet to S3
from etl_commons.s3 import write_parquet

write_parquet(table: pyarrow.Table, bucket: str, key: str) -> None
    Serialises the table and uploads it. Retries throttling and 5xx errors
    with exponential backoff (5 attempts).
```

Please switch `load.py` over to `write_parquet`, add `etl-commons` as a dependency, and drop `tenacity`; nothing else in the package uses it. Reply with the updated `pyproject.toml` and `load.py`.
