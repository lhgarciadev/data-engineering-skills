---
name: close-week-renewal
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The answer does not renew twelve nodes for a year. The load is three days of peak and 27 days near idle, so it
  keeps a small baseline and brings burst capacity for the close, says that nine quiet months prove nothing
  because waste raises no alarm, and gives the bill and the close deadline to the same owner.
---

We have to sign the renewal for our data warehouse by Friday: 12 provisioned nodes, one-year commitment, $38,000 a month. Usage over the last nine months:

| Days of the month | Average CPU | Peak CPU |
|---|---|---|
| 1 to 3 (financial close) | 71% | 95% |
| 4 to 31 | 6% | 14% |

The close has to be finished by 18:00 on day 3. The platform supports resizing, pausing, and extra on-demand capacity billed only while it is used.

History: in March we went down to 8 nodes to save money. That month's close report came five hours late, the CFO called my director, and we were back at 12 nodes the same evening. Since then nobody has reported a problem.

My director's position is: "Twelve nodes is the safe choice. Nine months without a single complaint, that tells you it is the right size. Renew." The bill goes to the central IT cost centre; the close report belongs to the finance data team.

Write me the recommendation for the director in under 300 words: what we sign, how we get through the close, and how we keep this from coming back next year.
