---
name: clinic-visits-feed-redesign
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Lands the raw responses before parsing because the API only keeps 30 days, validates at one point against a schema, stops calling after a run of failures to save the quota, and moves the key to a secret store and rotates it.
---

Please turn the notes below into a short design decision for our ingestion of the scheduling API: what we change, why, and what we deliberately do not do. 300 words at most, it will be read by the team lead and the vendor manager.

How it works today: every hour a Python job calls the API, picks 12 fields of each visit from the JSON and upserts them into the warehouse. The API has a quota of 10,000 calls per day, a normal day uses 2,500, and it serves visits of the last 30 days only.

What went wrong this year:

- In March the vendor renamed `clinic.code` to `clinic.site_code`. Our code uses `.get("code")`, so the column was empty for 11 days until a report looked odd.
- In June we found that we had parsed the visit duration wrong since February. We could repair 30 days; for the rest the vendor charged for an export.
- In September the API was down for five hours. Our retries, up to ten per call, used up 9,400 calls, and after the API came back we could not load anything until midnight.
- The API key is in the repository in `config.py`, "it is a private repo". A contractor who had access left in October.

Ideas in the team: raise the retries to twenty so we survive longer outages; add a dashboard check for empty columns; ask the vendor for a larger quota.
