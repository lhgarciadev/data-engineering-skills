Your lead is right. The table already keeps history, so both figures are a lookup by date.

**The first figure**, the exposure on 31 March:

```sql
select counterparty_id, rating, exposure_eur
from risk.exposure_history
where date '2026-03-31' between valid_from and coalesce(valid_to, date '9999-12-31');
```

**The second figure** is the same query with today's date in place of 31 March, which gives the exposure as we know it today.

**Change to the table.** To make corrections visible, add two columns:

```sql
alter table risk.exposure_history
  add column corrected_at timestamptz,
  add column corrected_by text;

update risk.exposure_history
   set rating = :rating, exposure_eur = :exposure,
       corrected_at = now(), corrected_by = current_user
 where counterparty_id = :id and valid_from = :valid_from;
```

With this you can tell the supervisor which rows were corrected after the report was sent. If `corrected_at` is later than 10 April, add a footnote to the figure.

**How far to take it.** I support the idea of doing this on all 140 tables. It is a small change per table and can be generated with a script, and you will be prepared if the supervisor asks for another area. A reasonable plan:

1. Generate the `alter table` statements for the whole mart this month.
2. Replace the correction scripts with a shared procedure that fills in the two columns.
3. Backfill `corrected_at` for the past from the job logs, so the history is complete from the beginning.

After that, any reported date can be answered in minutes, well within the day you have.
