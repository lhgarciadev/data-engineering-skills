---
name: port-udfs-to-scala
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The response declines the Scala rewrite, corrects the diagnosis (rows are serialized to Python worker processes on the executors, py4j is only on the driver), and gives each function its own fix: built-in functions, a pandas UDF, and a grouped pandas function.
---

Our store-analytics job (PySpark 3.5) spends 70% of its time in three Python UDFs. The tech lead has a proposal: "Every row goes through py4j, which is slow by design. We rewrite the UDFs in Scala." It would take two engineers six weeks, and neither of them has written Scala before.

The three functions:

```python
@udf(StringType())
def clean_sku(s):                       # 2.1 billion rows
    return s.strip().upper().replace("-", "") if s is not None else None

@udf(DoubleType())
def risk_curve(x):                      # 2.1 billion rows
    return float(scipy.special.expit(1.7 * x - 0.3) * scipy.special.gamma(x + 1))

@udf(DoubleType())
def weekly_trend(points):               # one call per store, after collect_list, 9,000 stores
    ys = np.array([p.sales for p in sorted(points, key=lambda p: p.week)])
    return float(np.polyfit(np.arange(len(ys)), ys, 1)[0])
```

`weekly_trend` will soon have to return one row per product group in each store instead of a single number.

I have to answer the tech lead today. Give me the decision, correct the reasoning if it needs correcting, and say what to do with each function, in priority order. Under 300 words; code only where it helps.
