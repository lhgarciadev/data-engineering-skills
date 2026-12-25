---
name: two-days-before-handover
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Puts repeated rows and swallowed errors first, drops the parallel rewrite of a job nobody has profiled and that has hours to spare, aims tests at the edge cases with a fake source instead of a coverage number, adds searchable logs and an alert on row counts.
---

I hand this pipeline over to the operations team on Friday and have two working days. I cannot do all of the list, so tell me what to do, in which order, and what to leave out, with one line of reasoning each. Maximum 300 words.

The job reads bookings from an API every night at 01:00, cleans them and appends them to `raw.bookings`. It takes 35 minutes; the first consumer reads at 06:00.

What happened in the last two months:

- Twice the job died near the end, operations restarted it, and revenue was too high until somebody deleted rows by hand.
- On 3 November it finished green with 14 rows instead of about 20,000. Finance found out four days later.
- A customer asked why booking 88123 was missing. I searched for an afternoon; the log only has lines like `error in row, skipping`.
- `clean()` broke on an empty day and on a booking without a country. Both times it was found in production.

My list:

a. Rewrite the cleaning step with multiprocessing, it feels slow (I guess that is where the time goes)
b. Raise test coverage from 40% to 90%, using the live API in the tests
c. Make a restart safe
d. Stop skipping rows without a trace
e. Better logs
f. Some kind of alert when a run is wrong
g. Move the connection strings out of the code
