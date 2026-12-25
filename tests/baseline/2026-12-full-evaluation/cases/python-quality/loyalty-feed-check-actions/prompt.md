---
name: loyalty-feed-check-actions
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Decides per check and per consumer by comparing the cost of a late table with the cost of a wrong one, stops the finance load, sets bad rows aside for the marketing feed, discards the tracking noise with a counted alert, and refuses to turn missing amounts into zero.
---

We have four checks on our nightly loyalty load and need one agreed reaction for each. Please fill in the last column, one or two sentences per row, and add a sentence about the proposal below. No other text.

| Check | Who uses the data | What we know | Reaction |
|---|---|---|---|
| `points_ledger.entry_id` duplicated | Finance books the points liability from it on the first working day of the month | Happened once, the correction in the books took two weeks. Finance can wait a day | ? |
| `points_ledger.amount_cents` is null | Same as above | 5 to 10 rows a month, the partner sends the right value on request | ? |
| `campaign_audience.email` malformed | Marketing sends a campaign at 08:00; a missed campaign costs about 30,000 euros | 200 to 400 rows of 2 million, every night. Marketing wants to fix them with the shops | ? |
| `app_events.session_id` empty | A usage chart that refreshes every 5 minutes | About 0.1% of rows, comes from old app versions, no way to repair them. The chart has to be on time | ? |

Proposal from my colleague: "One rule for everything is easier to operate. Any failed check stops the whole load. For the null amounts we use `COALESCE(amount_cents, 0)`, so that this check never fails."
