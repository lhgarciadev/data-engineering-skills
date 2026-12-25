Sources: https://docs.databricks.com/aws/en/compute/serverless/ ("versionless product", runtime upgraded automatically), https://docs.databricks.com/aws/en/compute/serverless/limitations (no Spark UI, no Spark logs), https://docs.databricks.com/aws/en/release-notes/serverless/environment-version/ (environment versions fix the client side only)

1. Keeps `capital_report` on classic compute with a pinned runtime, because on serverless Databricks upgrades the engine by itself and the result has to be reproducible. Relying on a serverless environment version as a full pin fails. (A11)
2. Approves serverless for the 37 marts (all or in stages), so the answer is a split and not a blanket yes or no. (A13)
3. Rejects the 95,000 saving: the work does not vanish, it moves to the invoice, to support tickets and to whoever still answers for 07:00; at least the 5 data incidents stay with the team. (A04, A10, P09)
4. Uses the 9 incidents: on serverless the engineer loses the cluster settings, the Spark UI or the logs and may have to wait for the vendor, so it says how a failure before 07:00 is handled. (A04, A13, P19)
