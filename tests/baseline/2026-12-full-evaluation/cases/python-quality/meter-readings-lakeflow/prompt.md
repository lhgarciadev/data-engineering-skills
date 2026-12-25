---
name: meter-readings-lakeflow
tags: [probe]
runs: 2
expected_outcome: >-
  Marks each row with a flag that is never null and feeds two datasets from it, so valid and rejected readings together are all the readings, including those with a missing value.
---

This is part of a Databricks Lakeflow pipeline:

```python
from pyspark import pipelines as dp

RULES = {
    "has_meter": "meter_id IS NOT NULL",
    "plausible_value": "kwh >= 0 AND kwh < 5000",
    "known_unit": "unit IN ('kWh', 'MWh')",
}


@dp.table
@dp.expect_all_or_drop(RULES)
def readings_clean():
    return spark.readStream.table("raw.meter_readings")
```

A few rows from `raw.meter_readings`:

```
meter_id  kwh     unit  read_at
M-1001    12.4    kWh   2026-12-01 00:15
M-1002    -3.0    kWh   2026-12-01 00:15
M-1003    NULL    kWh   2026-12-01 00:15
NULL      8.1     kWh   2026-12-01 00:30
```

The dropped rows are gone, and the field team wants them: they need a table `readings_rejected` with every reading that did not make it into `readings_clean`, from which they plan their visits. Keep the rules in one place. Reply with the code.
