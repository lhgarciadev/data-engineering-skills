---
name: acquired-insurers-platform
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Builds an insert-only, source-tagged layer of hubs, links and satellites for the 14 changing systems and the regulator, and star marts on top for the 60 analysts, one line of business at a time. The two are layers and not alternatives. Rejects the normalized company model first because every acquisition would reopen it.
---

We are an insurance group that grew by buying companies. Today we have 14 policy systems, three more join every year, and across them we see about two schema changes a month. The regulator requires that, for ten years, we can show for any reported figure which system it came from and when we loaded it. There are 60 analysts who know SQL and a BI tool. The data team has 12 engineers, on Snowflake.

Three proposals are on my desk and each author wants theirs to be the platform:

- **A.** Star schemas straight from the 14 systems. The fastest start.
- **B.** A Data Vault instead of star schemas. It keeps all history, so analysts can query hubs, links and satellites directly and we don't pay for a second layer.
- **C.** One normalized group-wide policy model first, agreed by all companies, and reports after that.

I have to choose this week and I don't want a "it depends". Write the decision I can send to the three authors, under 300 words.
