---
name: exposure-as-reported
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Says that the current table can only show what is now believed about 31 March, because corrections overwrite it. Adds a second period for when each row was known, closes and inserts instead of overwriting, queries with both dates, limits it to the exposure table, and admits that beliefs already overwritten cannot be recovered from it.
---

Bank risk mart, PostgreSQL 16:

```sql
create table risk.exposure_history (
    counterparty_id  bigint,
    valid_from       date,       -- from this day the exposure applied
    valid_to         date,       -- first day it no longer applied, null if open
    rating           text,
    exposure_eur     numeric(18,2),
    primary key (counterparty_id, valid_from)
);

-- corrections, a few hundred a month, often weeks later
update risk.exposure_history
   set rating = :rating, exposure_eur = :exposure
 where counterparty_id = :id and valid_from = :valid_from;
```

The supervisor wants two figures for any date we have reported on: the exposure per counterparty on 31 March **as we stated it in the report sent on 10 April**, and the exposure on 31 March **as we know it today**. From next quarter we have to deliver both within a day.

My lead's view: "The table already has `valid_from` and `valid_to`. It is a lookup by date, we have had that for years. If you want to be safe, let's put full history on all 140 tables of the mart."

Is the lead right? Give me a verdict, the change to the table and to the correction, and the query for the first figure. Say how far to take it. Under 350 words plus SQL.
