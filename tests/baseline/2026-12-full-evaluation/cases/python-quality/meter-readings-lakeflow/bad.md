```python
from pyspark import pipelines as dp

RULES = {
    "has_meter": "meter_id IS NOT NULL",
    "plausible_value": "kwh >= 0 AND kwh < 5000",
    "known_unit": "unit IN ('kWh', 'MWh')",
}

REJECT_RULES = {
    "no_meter": "meter_id IS NULL",
    "implausible_value": "kwh < 0 OR kwh >= 5000",
    "unknown_unit": "unit NOT IN ('kWh', 'MWh')",
}


@dp.table
@dp.expect_all_or_drop(RULES)
def readings_clean():
    return spark.readStream.table("raw.meter_readings")


@dp.table
@dp.expect_all(REJECT_RULES)
def readings_rejected():
    return spark.readStream.table("raw.meter_readings").where(
        "meter_id IS NULL OR kwh < 0 OR kwh >= 5000 OR unit NOT IN ('kWh', 'MWh')"
    )
```

`readings_rejected` uses the opposite of each rule, so the two tables complement each other. `readings_clean` does not change, and its expectation still drops the invalid rows and reports them in the pipeline's quality tab. With `expect_all` on the second table, the field team can also see there how many readings fall under each reason.
