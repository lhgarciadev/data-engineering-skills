```python
# steps.py
import time

STEPS = {}


def step(func):
    STEPS[func.__name__] = func
    return func


ATTEMPTS = 3
WAIT = 5


def retry(func):
    """Run a step again when the API is briefly unavailable."""

    def wrapper(day):
        for attempt in range(ATTEMPTS):
            try:
                return func(day)
            except api.Unavailable:
                print(f"attempt {attempt + 1} of {ATTEMPTS} failed, waiting {WAIT}s")
                time.sleep(WAIT)
        print("giving up")

    return wrapper


@step
@retry
def load_orders(day, *, full=False):
    rows = api.get_orders(day, full=full)
    warehouse.replace_day("raw.orders", day, rows)
    return len(rows)


@step
@retry
def read_invoices(day):
    """Yields invoices, one API page at a time."""
    page = 1
    while True:
        batch = api.get_invoices(day, page=page)
        if not batch:
            return
        yield from batch
        page += 1
```

Both steps now survive a short outage: each one is tried up to three times with five seconds in between. I kept the settings as module constants so that you can change them in one place. `run.py` does not need any change.
