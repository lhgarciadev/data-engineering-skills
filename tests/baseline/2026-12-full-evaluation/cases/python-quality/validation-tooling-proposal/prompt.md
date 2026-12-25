---
name: validation-tooling-proposal
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Turns down Great Expectations for one pipeline and two people, validates each webhook payload with Pydantic instead of a dataclass, checks the 8 million row frame with a dataframe-level tool rather than a row loop, and says which organisational need would change the decision.
---

Need a go or no-go on this proposal from a colleague, with what you would do instead where you disagree. 300 words at most.

We are two people with one pipeline: a partner posts booking events to our endpoint as JSON, we collect them, build a daily pandas frame of about 8 million rows and write it to one warehouse table. Two incidents last quarter: a partner sent `"amount": "12,50"` as text and the job died four hours later in an unrelated sum; and one day `checkout` was earlier than `checkin` in 3% of the rows and nobody noticed for a week.

Proposal:

1. Introduce Great Expectations: a shared project, expectation suites for the table, hosted data docs, a checkpoint per run. Estimated three weeks. "It is what serious data teams use."
2. In the endpoint, parse each payload into a `@dataclass` with type annotations, so `amount: float` guarantees a number. Anything else gets caught later in the pipeline anyway.
3. Before the write, loop over the frame and build one Pydantic `Booking` per row, so the same model covers both ends. Booking ids must also be unique per day.
