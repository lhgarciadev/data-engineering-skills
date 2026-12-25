I would approve it. Spark is lazy, so nothing in `build_exposure` is evaluated until its write runs. That means a renamed column can only show up once an action processes data, and the cheapest way to force that early is to run the job on a small sample. A 5% sample at 20:00 gives the team five hours to react.

It also covers the text in `amount`, since the sample goes through the same casts and will hit the same rows.

To keep the cost down I would reuse the same entry point with a flag:

```python
def main(spark, day, sample=None):
    ledger = build_ledger(spark, day)
    if sample:
        ledger = ledger.sample(sample)
    ledger.write.mode("overwrite").parquet(f"{OUT}/ledger/day={day}")

    exposure = build_exposure(spark, day)
    if sample:
        exposure = exposure.sample(sample)
    exposure.write.mode("overwrite").parquet(f"{OUT}/exposure/day={day}")
```

At $1,400 a month this is cheaper than one more broken month-end close.
