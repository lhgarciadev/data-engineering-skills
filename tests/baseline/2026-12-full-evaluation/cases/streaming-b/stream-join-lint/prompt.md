---
name: stream-join-lint
tags: [probe]
runs: 2
expected_outcome: >-
  The lint mirrors Spark 4.2: inner needs nothing (warn about state); left outer and left semi need right watermark plus range; right outer needs left; full outer needs one side; outer joins append only, inner and semi append or update.
---

Our teams write stream-stream joins on Spark 4.2 and find out at deploy time that Spark refuses the query. I want a check in CI that fails earlier, with the same rules Spark applies, no stricter.

Each job already declares its joins in a small file, so the input is this:

```python
@dataclass
class StreamJoin:
    name: str
    join_type: str            # "inner", "left_outer", "right_outer", "full_outer", "left_semi"
    left_watermark: bool      # withWatermark on the left input
    right_watermark: bool     # withWatermark on the right input
    time_bound: bool          # event-time range (or window equality) in the join condition
    output_mode: str          # "append", "update", "complete"
```

Write `check(join: StreamJoin) -> tuple[list[str], list[str]]` that returns `(errors, warnings)`. An error means that Spark 4.2 would reject the query. A warning means that Spark accepts it but we should talk to the author, for example because the state would not be cleaned up.

Reply with the Python file only, with the rules readable at the top. No tests.
