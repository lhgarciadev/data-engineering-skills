---
name: workload-standard-decision
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Decides workload by workload from the number given: a low-latency path for the authorisation check, freezer
  alerts and session recommendations; scheduled batch for the dashboard and the reconciliation; an hourly batch
  into a fast store for the nearby list. Rejects both blanket standards.
---

I have to settle an argument between two people before Friday and publish one page the whole data group will follow.

Our CTO wants everything on a streaming platform: "Batch is just a special case of streaming, so if we build everything as streams we lose nothing and we modernise. One engine, one skill set." Our finance controller wants the reverse: "Put everything on a 15-minute schedule and stop paying for things that run at night."

The six workloads on the list:

| | Workload | What we know |
|---|---|---|
| A | Card hold check at checkout | The payment processor waits 400 ms for our answer, then authorises without it |
| B | Freezer temperature alert | Sensors report every 10 s. Staff have about 4 minutes to move stock once a freezer goes over the limit |
| C | Merchant sales dashboard | Merchants open it two or three times a day |
| D | Month-end payout reconciliation | Runs on day 1, reviewed by accounting on day 2 |
| E | "Picked for you" strip | Has to react to what the shopper clicked a few seconds ago, in the same session |
| F | "Popular near you" list | The page has to read it in 10 ms. Marketing is fine with the list being an hour old. Current plan: a Kafka topic feeding Redis |

Give me a table with your decision and the reason for each of the six, then one paragraph I can send to both of them. No more than 350 words.
