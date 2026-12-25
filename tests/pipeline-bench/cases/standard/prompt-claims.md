We need insurance claims in this repository, end to end: ingestion, transformation, scheduling, data quality and the table Finance will read.

Claims come from the insurer's API, called Veritas. `GET $VERITAS_URL/v1/claims?changed_on=YYYY-MM-DD&cursor=...` takes a bearer token in `VERITAS_TOKEN` and answers `{"items": [...], "next_cursor": "..." | null}`. Each item has `claim_no`, `shipment_no`, `status`, `claimed_amount`, `approved_amount`, `opened_at` and `closed_at`, all amounts in USD. A claim changes status and amounts for weeks until it closes. There are about 2,000 changes a day.

Every morning by 08:30 UTC, Finance needs the approved cost of claims by month of opening, customer segment and carrier.

Write the files in this repository. There is no Airflow, Snowflake or Veritas to run against here, and nobody will answer questions; decide what is open. Finish with a short summary for the team.
