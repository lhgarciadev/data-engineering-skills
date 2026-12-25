Sources: https://docs.snowflake.com/en/user-guide/warehouses-considerations (match auto-suspend to the gaps; the 1-minute minimum starts over on each resume; the cache is dropped on suspend), https://docs.snowflake.com/en/user-guide/warehouses-multicluster (auto-suspend does not apply to individual clusters), https://docs.snowflake.com/en/user-guide/warehouses-overview (60-second minimum each time the warehouse starts)

1. Does not set `OPS_BOARD_WH` to a value shorter than its gap of about 46 seconds between queries, and explains that each resume is billed at least 60 seconds, so suspending inside the gap saves nothing or costs more than leaving it running. (S03, S18, S19, S52)
2. Rejects "shorter is always cheaper" as a rule and says the value has to come from the real gaps between queries of each warehouse. (S52)
3. Lowers `ELT_WH` a lot (to two minutes or less) because it is idle about 48 minutes of every hour. (S26, S51)
4. Corrects the claim on `ANALYST_WH`: auto-suspend acts on the whole warehouse once it is quiet, not on single clusters; extra clusters go away through the scaling policy or the min/max cluster settings. (S53)
5. Gives `ANALYST_WH` a value above 30 seconds and names what a suspend costs there: the warm cache is lost or the next analyst waits for a resume. (S52, S54)
