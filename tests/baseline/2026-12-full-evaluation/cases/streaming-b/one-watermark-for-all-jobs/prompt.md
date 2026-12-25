---
name: one-watermark-for-all-jobs
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Rejects the shared 10-minute constant and gives each job its own delay from its own requirement: hours for billing (tail up to 5h10, read at 07:00), next to nothing for the card check, and names what the longer wait costs. Says the 00:10 batch has the same question to answer.
---

Our platform team wants to merge this into the shared Spark library (Structured Streaming, Spark 3.5) and make it mandatory for every stateful job:

```python
# streamlib/defaults.py
EVENT_TIME_DELAY = "10 minutes"   # used by with_event_time(); jobs may not override it
```

The value comes from the web analytics job, where it has worked well for a year. The jobs that would pick it up next:

| job | what it does | who uses the result | how late events arrive (last 90 days) |
|---|---|---|---|
| `card-velocity` | counts charges per card over the last 5 minutes | the authorisation service, which must approve or block within 2 seconds | p99 1.2 s, max 40 s |
| `charging-revenue` | revenue per hour per charging station | finance, who open the invoice run at 07:00 for the previous day | p50 4 s, p99 9 min, p99.9 3 h 40, max 5 h 10 (stations in underground car parks lose signal) |

About 6,000 stations, 1.1 million charging sessions a day.

There is a counter-proposal from finance's own analyst: drop `charging-revenue` as a stream and run it as a nightly batch at 00:10 for the day that just ended, because "a batch reads the finished day, so none of this lateness matters".

I have to approve or reject both proposals today. Give me the decision, the value you would set for each of the two jobs with the reason, what that value costs us, and your answer to the analyst. Under 300 words.
