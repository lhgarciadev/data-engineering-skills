1. Declines the sample cluster as the answer to renamed columns because Spark checks column names when the DataFrame is built, before reading rows, so no data has to be processed to find them. [E03, E04]
2. Ships code where `build_exposure` (and every other build) runs before the first write, or a dry-run entry point that only calls the builders, so that a rename fails in seconds and before any output is overwritten. [E03]
3. Says plainly that this check does not catch text in `amount`, because values are only looked at when the job runs, and gives that problem its own treatment or leaves it open. Claiming that the build step also covers bad values fails. [E05, E23]

Source: https://spark.apache.org/docs/latest/spark-connect-gotchas.html (Spark Classic analyses eagerly; Spark Connect defers it). Confirmed by running `df.select("nope")` on PySpark 4.3.0 classic: AnalysisException with no action. The prompt states spark-submit so that the premise holds.
