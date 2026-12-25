# invoice-sync-change-source

1. Chooses Change Tracking (`CHANGETABLE` with the change version) and gives the reason that fits this case: the engine records every insert and update, including those of the billing script. (E-change-tracking). Source: https://learn.microsoft.com/en-us/sql/relational-databases/track-changes/work-with-change-tracking-sql-server
2. Rejects `invoice_id` because it only finds new rows and misses updates to existing invoices. (E-pk-not-sequence)
3. Rejects `updated_at` as the only signal because the 40,000 invoices corrected by the script would never be picked up. (E-app-timestamp)
4. Rejects Debezium and Kafka because the one-hour requirement is met by polling, and a new platform for three people has no requirement behind it. (E-polling-vs-cdc)
5. Corrects the draft task: the position is saved only after the load succeeded, otherwise a failed load skips those rows for good. (E-watermark-after-success)
