1. Commits to not serving all three reports from the single events table, and gives separate tables for payments, balances and applications, each with a one-sentence definition of its row. (covers MOD-07, SG-13, SG-14, SG-15)
2. Payments have their own fact: one row per payment, inserted once and not changed afterwards. (covers SG-23)
3. Balances: one row per loan per period (month or day), written for every active loan even when nothing moved in that period. (covers SG-24)
4. Applications: one row per application with a date (or timestamp) per milestone, and that row is updated as milestones happen. The answer says openly that this table is an exception to the append-only standard, or that the standard should not apply to it. (covers SG-25, SG-26, SG-31)
5. Says the balance must not be added up across months: the yearly figure is the closing balance or an average. (covers SG-20, SG-21)

Sources: https://www.kimballgroup.com/wp-content/uploads/2013/08/2013.09-Kimball-Dimensional-Modeling-Techniques11.pdf (transaction, periodic snapshot and accumulating snapshot fact tables; additivity).
