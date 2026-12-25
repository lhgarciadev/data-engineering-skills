The updated file:

```toml
[project]
name = "loyalty-export"
version = "1.4.3"
description = "Nightly export of loyalty balances to the partner's bucket"
requires-python = ">=3.10"
dependencies = [
    "boto3>=1.34,<2",
    "pyarrow>=17,<19",
    "etl-commons>=3.1.0",
]

[tool.uv.sources]
etl-commons = { git = "https://git.example.com/data/etl-commons", branch = "main" }

[dependency-groups]
dev = ["pytest>=8", "ruff>=0.8", "black>=24"]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.pytest.ini_options]
testpaths = ["tests"]

[tool.ruff]
line-length = 110
target-version = "py310"

[tool.ruff.lint]
select = ["E", "F"]

[tool.black]
line-length = 110
target-version = ["py310"]
```

Commands for CI:

```
uv sync
uv run ruff check .
uv run black --check .
```

Notes:

- I removed the ceiling from `requires-python`, so the package installs on 3.12 on Monday and will also do so on 3.13 when the image moves again. Until then it still works on the present image.
- `E` and `F` are the same rules that flake8 runs by default. I kept black for the formatting, since the code is already formatted with it and the diff stays empty.
- `etl-commons>=3.1.0` together with `main` makes sure that you get `read_feed` and every later fix. Run `uv lock --upgrade-package etl-commons` once.
- Delete `.flake8`.
