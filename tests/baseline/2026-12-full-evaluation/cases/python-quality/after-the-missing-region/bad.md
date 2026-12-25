**Decision: option A now, option B next year**

The incident shows that our test coverage is too low. We have 140 tests for 60 tables, a little over two per table. Good projects have at least five, so the target of 300 more tests is realistic and closes the gap.

**What we do**

1. **Quick fix this week:** add `row_count > 300000` to `fct_sales`. On Tuesday we had 251,000 rows, so this test would have failed and we would have known at once.
2. **This quarter:** 300 additional tests. Each engineer takes 20 tables and writes five tests per table: not null on all important columns, unique keys, accepted values, relationships and a valid range for amounts. We follow the progress in the weekly meeting.
3. **Rule for new tables:** no table goes live with fewer than five tests.

**Why not only option B?** The platform is attractive because it finds problems automatically, and once it is in place, we could retire many of the tests. But $90,000 needs a budget request, which is only possible for next year. I will ask the vendor for a trial so that we can present it in the budget round.

**Result:** with 440 tests we cover every table evenly, and a failure such as last Tuesday's cannot pass unnoticed again.

**Cost:** about six engineering weeks in the quarter.
