---
name: batch-image-python-312
tags: [probe]
runs: 2
expected_outcome: >-
  Moves both bounds of requires-python to 3.12 and keeps every tool's Python target in line, replaces flake8,
  isort and black with ruff covering lint, imports and formatting, and pins etl-commons to the v3.1.0 tag
  instead of the branch.
---

On Monday the image of our batch service goes from Python 3.10.14 to 3.12.7; there's only that version in it. Please update the `pyproject.toml` of `loyalty-export`, which runs there:

```toml
[project]
name = "loyalty-export"
version = "1.4.2"
description = "Nightly export of loyalty balances to the partner's bucket"
requires-python = ">=3.10,<3.11"
dependencies = [
    "boto3>=1.34,<2",
    "pyarrow>=17,<19",
    "etl-commons",
]

[tool.uv.sources]
etl-commons = { git = "https://git.example.com/data/etl-commons", branch = "main" }

[dependency-groups]
dev = ["pytest>=8", "flake8>=7", "isort>=5", "black>=24"]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.pytest.ini_options]
testpaths = ["tests"]

[tool.black]
line-length = 110
target-version = ["py310"]

[tool.isort]
profile = "black"
line_length = 110
```

(`.flake8` contains only `max-line-length = 110`.)

While you're at it:

- Replace flake8, isort and black with ruff, with the same checks and the same line length.
- We need `read_feed` from `etl-commons`, which came out yesterday in release 3.1.0 (tag `v3.1.0`). We've been on whatever was there, so make sure that we get it.

Reply with the full file, and the commands that CI should run in place of the three old ones.
