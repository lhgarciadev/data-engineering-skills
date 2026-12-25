---
name: step-registry-retry
tags: [probe]
runs: 2
expected_outcome: >-
  The decorator keeps the function name for the registry, passes arguments and results through, retries generator steps while they are being consumed rather than only when they are created, and raises the original error after the last attempt with growing waits.
---

Our small runner finds steps by name, `python run.py load_orders 2026-12-01`:

```python
# steps.py
STEPS = {}


def step(func):
    STEPS[func.__name__] = func
    return func


@step
def load_orders(day, *, full=False):
    rows = api.get_orders(day, full=full)
    warehouse.replace_day("raw.orders", day, rows)
    return len(rows)


@step
def read_invoices(day):
    """Yields invoices, one API page at a time."""
    page = 1
    while True:
        batch = api.get_invoices(day, page=page)
        if not batch:
            return
        yield from batch
        page += 1


# run.py
import sys
from steps import STEPS, warehouse

name, day = sys.argv[1], sys.argv[2]
result = STEPS[name](day)
if name.startswith("read_"):
    result = warehouse.replace_day("raw." + name.removeprefix("read_"), day, list(result))
print(name, result)
```

`api` raises `api.Unavailable` for a few seconds now and then, in any of its calls, and the step then has to be started again by hand. Write a `retry(attempts=..., wait=...)` decorator that we can put on both steps below `@step`, and show the two steps with it applied. No new dependencies. Reply with the updated `steps.py`.
