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

result = EvaluateDataQuality.apply(
    frame=claims,
    ruleset=RULES,
    publishing_options={"dataQualityEvaluationContext": "claims", "enableDataQualityResultsPublishing": True},
)

failed = result.toDF().filter("Outcome = 'Failed'")
if failed.count() > 0:
    failed.show(truncate=False)
    raise RuntimeError("Data quality rules failed, nothing was written")

claims.toDF().write.mode("overwrite").parquet(
    f"s3://claims.example.com/curated/day={args['day']}/"
)
```

The job now stops as soon as one of the rules fails, so rows that break a rule can no longer reach `curated`. The claims office finds the failed rules in the job log and in the data quality tab of the Glue console, and once they have corrected the source, you start the job again for that day.
