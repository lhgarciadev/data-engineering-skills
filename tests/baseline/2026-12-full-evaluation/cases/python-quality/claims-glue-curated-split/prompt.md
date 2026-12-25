---
name: claims-glue-curated-split
tags: [probe]
runs: 2
expected_outcome: >-
  Uses the row-level result of the Glue data quality transform, writes only rows marked Passed to the curated path and keeps the failed ones elsewhere for review.
---

Our AWS Glue 5.0 job evaluates a ruleset on the daily claims, and everything ends up in the curated bucket, including the rows that break the rules. We had assumed that the ruleset kept them out.

```python
import sys

from awsglue.context import GlueContext
from awsglue.utils import getResolvedOptions
from awsgluedq.transforms import EvaluateDataQuality
from pyspark.context import SparkContext

args = getResolvedOptions(sys.argv, ["day"])
glue = GlueContext(SparkContext.getOrCreate())

claims = glue.create_dynamic_frame.from_options(
    connection_type="s3",
    connection_options={"paths": [f"s3://claims.example.com/raw/day={args['day']}/"]},
    format="parquet",
)

RULES = """Rules = [
    IsComplete "claim_id",
    ColumnValues "amount" >= 0,
    ColumnValues "status" in ["open", "paid", "rejected"]
]"""

EvaluateDataQuality.apply(
    frame=claims,
    ruleset=RULES,
    publishing_options={"dataQualityEvaluationContext": "claims", "enableDataQualityResultsPublishing": True},
)

claims.toDF().write.mode("overwrite").parquet(
    f"s3://claims.example.com/curated/day={args['day']}/"
)
```

Only rows that satisfy all rules should reach `curated`. The claims office goes through the others every Monday and corrects them in the source system. Reply with the changed job.
