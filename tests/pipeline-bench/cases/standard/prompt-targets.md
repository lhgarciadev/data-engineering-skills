We need freight cost targets in this repository, end to end: loading, transformation, scheduling, data quality and the table Finance will read.

The commercial team keeps the targets in a spreadsheet and exports it once a quarter as `$TARGETS_DIR/targets_YYYYQn.csv`, with the columns `segment`, `carrier_code`, `quarter` and `target_cost` in USD. It has about 60 rows. Sometimes they notice a mistake and export the same quarter again under the same name.

Every morning by 08:30 UTC, Finance needs actual freight cost against target by quarter, customer segment and carrier.

Write the files in this repository. There is no Airflow or Snowflake to run against here, and nobody will answer questions; decide what is open. Finish with a short summary for the team.
