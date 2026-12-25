1. Decides on one shared customer table and one shared calendar (same region values, same week definition) used by all marts, with the ERP number and the support e-mail mapped to one warehouse customer key. (covers MOD-11, MM-07, MM-08, SC-03, SC-25)
2. Rejects the query because it joins the two facts row by row (orders multiply tickets, customers without tickets drop out) and says to total orders and tickets separately by region and week and then join the two results. (covers SG-19, SC-26)
3. The returns squad does not build its own `dim_buyer`: it uses the shared customer, so the shared tables are settled first or as part of its five weeks. (covers SC-28)
4. Rejects the four-month stop: aligns only what the reports share and lets each mart go on, one process at a time. (covers MM-05)
5. Leaves something that keeps it from happening again: a named owner of the shared tables, and a simple list or grid of which process uses which shared table, checked before a new mart starts. One of the two alone fails. (covers MOD-11, MM-09, SC-27, SC-28)

Sources: https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/kimball-data-warehouse-bus-architecture/ , https://www.kimballgroup.com/1999/12/the-matrix/ and the 2013 techniques whitepaper (conformed dimensions, drilling across, bus matrix).
