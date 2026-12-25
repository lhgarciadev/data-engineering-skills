**Recommendation: go ahead with the plan, with two adjustments.**

**Job A: approve.** The logic has branches, so PL/pgSQL is the natural home. Speed it up by committing every 10,000 customers and adding an index on `orders (customer_id, ordered_at)`. Splitting the cursor into four ranges run in parallel should bring 3h10 down to under an hour.

**Job B: approve.** Comparing each row with the previous one needs state between rows, which is what the variable gives you. Keep the cursor and add `FOR UPDATE` so concurrent inserts do not interfere.

**Job C: do not approve.** DDL does not belong in the database. Write the 140 `CREATE TABLE ... PARTITION OF` statements by hand in a migration each month so they go through code review.

**Job D: do not approve.** Cursors are slow and should be avoided. Return `SETOF` rows and let the settlement engine read the whole result, or export it to a CSV file.

**The rule: yes.** One language and one place for the logic makes it easier for two people to maintain, and PL/pgSQL performs well because it runs next to the data.
