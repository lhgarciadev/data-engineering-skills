---
name: account-feed-small-container
tags: [probe]
runs: 2
expected_outcome: >-
  Streams the file in one pass, counts rows as it goes and checks the trailer before writing, does not use groupby on the unsorted file, keeps the previewed rows in the totals, and uses compact per-account state.
---

This job moves to a container with 2 GB of memory. The feed is a 60 GB pipe-separated file with around 900 million lines and 5 million distinct accounts.

```python
import csv
import logging

log = logging.getLogger(__name__)


class AccountTotal:
    def __init__(self, account_id):
        self.account_id = account_id
        self.count = 0
        self.cents = 0


def read_rows(path):
    with open(path, encoding="utf-8") as f:
        return [line.rstrip("\n").split("|") for line in f]


def run(path, out_path):
    rows = read_rows(path)
    trailer = rows.pop()                      # TRL|<number of rows before it>
    if int(trailer[1]) != len(rows):
        raise ValueError("incomplete file")
    log.info("preview: %s", rows[:5])
    good = [r for r in rows if len(r) == 4]
    log.info("%d malformed rows", len(rows) - len(good))
    totals = {}
    for _, account_id, _, cents in good:
        t = totals.setdefault(account_id, AccountTotal(account_id))
        t.count += 1
        t.cents += int(cents)
    with open(out_path, "w", newline="") as out:
        w = csv.writer(out)
        for t in totals.values():
            w.writerow([t.account_id, t.count, t.cents])
```

First and last lines of yesterday's file:

```
2026-12-01T00:00:01|A-77120|card|1250
2026-12-01T00:00:01|A-10394|card|830
2026-12-01T00:00:02|A-77120|wire|99000
...
2026-12-01T23:59:59|A-55012|card|410
TRL|903118442
```

Rewrite it so it fits in the container, with the same output, the same log lines and the same check on incomplete files. A teammate suggested `itertools.groupby` on the account id so we never hold all the totals at once; use it if it helps. No new dependencies. Reply with the module and a short note on the teammate's idea.
