1. Says not to sign yet, and puts a rewrite of the job ahead of the extra nodes. [E13, E19]
2. Gives the mechanism with this job's numbers: Spark cannot see inside the Python lambdas, so it reads and converts all 140 columns and every row to Python although the job uses three columns and 8% of the rows. "DataFrames are faster" without that reason fails. [E13, E14, E19, F09]
3. Delivers a DataFrame or SQL version that filters on `status`, groups by `country`, and produces both `revenue` and `payments`. [E19, F09]
4. Gives a check that costs no full run: look at the physical plan for the short column list in the scan and the pushed `status` filter. [E15, F07, F09]

Sources: https://spark.apache.org/docs/latest/sql-data-sources-parquet.html , https://spark.apache.org/docs/latest/sql-programming-guide.html
