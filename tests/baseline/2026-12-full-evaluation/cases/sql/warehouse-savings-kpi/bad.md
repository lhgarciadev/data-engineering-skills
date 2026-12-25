Keep the KPI. TB scanned is simple, every platform reports it, and it is the main driver of analytics cost everywhere: the less data a query reads, the less we pay.

Suggested wording: "Reduce TB scanned across BigQuery, Snowflake, Synapse and Fabric by 30% by June, measured monthly from each platform's query history."

How it applies:

- **BigQuery ($31k):** we pay per TB, so a 30% cut saves about $9k a month.
- **Snowflake ($64k):** the largest bill, so the largest opportunity. Cutting scanned TB by 30% should bring it down by around $19k.
- **Synapse ($46k):** rewriting the heaviest queries to scan 30% less should save about $14k. The pool can stay on, since pausing it adds operational risk.
- **Fabric ($8k):** 30% fewer TB scanned gives roughly $2.4k.

The two engineers should start with the Snowflake queries in the top 200, then move to Synapse. Typical fixes are partition filters, removing `SELECT *`, and pre-aggregated tables.

Total expected saving: about $45k a month. We can report a single number to the board each month, which makes the program easy to follow.
