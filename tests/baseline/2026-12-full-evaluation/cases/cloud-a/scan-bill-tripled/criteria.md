Sources: https://cloud.google.com/bigquery/pricing (charged for columns selected even with LIMIT; errors and cached results not charged), https://docs.cloud.google.com/bigquery/docs/best-practices-costs (LIMIT on non-clustered tables, maximum bytes billed), https://docs.cloud.google.com/bigquery/docs/custom-quotas (per-project and per-user daily quotas)

1. Names the analysts' notebook queries as the cause using the numbers (210 to 1,460 TiB while storage moved about 1 percent), and drops or postpones the archiving as a way to cut this bill. (S04, S24, S30, K05)
2. Says a `LIMIT` does not reduce what is billed on this table because it is not clustered. (S32)
3. Says that neither failed queries nor results served from the cache are billed, so point 3 saves nothing. (S33)
4. Puts a hard cap on the meter first: a maximum of bytes billed per query, or a daily custom quota per user or project. Reminders, dashboards or alerts alone fail. (S34, P28)
5. Then gives the analysts a shape with a ceiling (a reservation with a maximum number of slots, or a small curated table or extract for their work) and leaves the predictable scheduled ELT out of that change. (S28, S35, P28)
