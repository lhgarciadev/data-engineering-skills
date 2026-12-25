1. Does not approve the optimization and recommends removing the Sunday update: the only report on city needs the value on the invoice date, so a stored city or zone does not have to change when the customer moves. This saves the whole USD 1,900 and not half. (covers LH-13)
2. Links the update to finance's question: it moved past invoices to the customers' new zone, which is why the filed quarter no longer matches. (covers LH-13)
3. Gives the replacement: the nightly load takes city and zone from the customer version valid on the invoice date, and the rows already overwritten are repaired once from the versions in `dim_customer` (joined by invoice date, end excluded). (covers SC-24)

Sources: https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/type-2/ . The rest follows from the prompt.
