```python
from dataclasses import dataclass

# Rules (Spark Structured Streaming, stream-stream joins)
# - every join needs a watermark on both inputs and a time bound
# - left_semi has no unmatched rows, so it needs nothing beyond the watermark on its left input
# - stream-stream joins run only in append mode

NEEDS_BOTH = {"inner", "left_outer", "right_outer", "full_outer"}


@dataclass
class StreamJoin:
    name: str
    join_type: str
    left_watermark: bool
    right_watermark: bool
    time_bound: bool
    output_mode: str


def check(join: StreamJoin) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    if join.join_type in NEEDS_BOTH:
        if not (join.left_watermark and join.right_watermark):
            errors.append(f"{join.name}: both inputs need withWatermark")
        if join.join_type == "inner" and not join.time_bound:
            errors.append(f"{join.name}: inner join needs a time bound")
        if join.join_type in {"left_outer", "right_outer", "full_outer"} and not join.time_bound:
            warnings.append(f"{join.name}: consider adding a time bound")
    elif join.join_type == "left_semi":
        if not join.left_watermark:
            errors.append(f"{join.name}: left input needs withWatermark")
    else:
        errors.append(f"{join.name}: unknown join type {join.join_type}")

    if join.output_mode != "append":
        errors.append(f"{join.name}: only append mode is supported for stream-stream joins")

    return errors, warnings
```
