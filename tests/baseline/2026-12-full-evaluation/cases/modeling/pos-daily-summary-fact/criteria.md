1. Does not approve the daily table as the base fact, and states in one sentence what a row of the base fact is instead: one line of one receipt (one product on one receipt). (covers MOD-01, MOD-04, MOD-22, SG-01, SG-14, SG-16, SG-28)
2. Gives the loss of detail as the reason and ties it to this request: once the vendor purges after 90 days, questions by SKU, promo, hour, cashier or basket can never be answered from the summary. Saying only that detail is "more flexible" fails. (covers SG-18, SG-29)
3. Keeps the daily store by category table only as a rollup computed from the line-level table, and presents it as optional or easy to add, change or drop later. (covers SG-17)
4. Answers the size argument with the given volume: 1.1M lines a day (about 400M a year) is small for this warehouse, so speed or size does not justify storing only the summary. (covers SG-29)

Sources: https://www.kimballgroup.com/wp-content/uploads/2013/08/2013.09-Kimball-Dimensional-Modeling-Techniques11.pdf (grain, aggregate fact tables). The size judgement is general engineering knowledge, not a vendor statement.
