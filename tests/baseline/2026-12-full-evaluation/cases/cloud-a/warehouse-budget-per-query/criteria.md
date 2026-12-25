Sources: https://docs.aws.amazon.com/redshift/latest/mgmt/serverless-billing.html (60-second minimum, per-second metering, connection-pool health checks trigger compute charges), https://aws.amazon.com/redshift/pricing/ (RPU-hours, no charge while idle, $0.375 example rate)

1. Says no, and says the unit is wrong: the charge is capacity held over time (RPUs multiplied by billed seconds), not a price per query, so the number of queries does not predict the bill. (A15, A17, S02, S03, S21, P25, K11)
2. Applies the 60-second minimum to the keep-alive statements and reaches a corrected figure of the right size: about 16 billed hours a day from the keep-alive alone, or a monthly total between $19,000 and $35,000. (S17, S18)
3. Makes removing, lengthening or redirecting the keep-alive a change before launch, tied to the fact that it keeps the workgroup from going idle. Only "monitor usage" or "set a budget alert" fails. (S51)
4. Says under which condition serverless stops being the right shape here, in terms of how many hours a day the compute is active (for example, if it stays active most of the day, price a provisioned cluster). (A18)
