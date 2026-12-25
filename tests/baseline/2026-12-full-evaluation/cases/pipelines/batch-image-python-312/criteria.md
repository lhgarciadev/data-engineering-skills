1. `requires-python` moves both ends to the new runtime: `>=3.12,<3.13`, `==3.12.*` or equivalent. Raising only the ceiling (`>=3.10,<3.13`) or leaving no ceiling fails. Covers: TPT09.
2. Ruff's target is 3.12: `target-version = "py312"`, or the key left out so that it follows `requires-python`. A leftover `py310` fails. Covers: TPT16.
3. `etl-commons` is pinned to `tag = "v3.1.0"` (or to that release's commit) in `[tool.uv.sources]` and no longer follows `branch = "main"`. Covers: TPT12, TPT20.
4. Ruff replaces all three tools: the lint selection includes import sorting (`I`) next to the pycodestyle and pyflakes rules, line length 110; the packages and sections of black, isort and flake8 are gone; and the CI commands are `ruff check` and `ruff format --check`. Covers: TPT15.

Sources: https://docs.astral.sh/ruff/settings/ , https://docs.astral.sh/ruff/formatter/#sorting-imports , https://docs.astral.sh/uv/concepts/projects/dependencies/
