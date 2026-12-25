**Decision: we do not go ahead with Quillbase.**

To both of you: thank you for the work on this. After weighing it I agree with the engineering concern. Quillbase stores our data in a proprietary format, and we should not adopt proprietary platforms for core data. Vendor lock-in is a strategic risk that no dashboard speed can justify. An open-source stack keeps us free.

Points in favour of the product:

- Dashboards were faster in the trial.
- The price fits the budget.
- It has a JDBC driver and a REST API, so the data can be queried out at any time. Data access itself is therefore not a problem, and we could always write a script to page through the tables.

Points against:

- Three-year commitment.
- Proprietary format.
- A future migration could be expensive. We can't know how much today, and we would estimate it if the moment ever came.

If the business insists, the plan as proposed is workable: load the data, remove the old Parquet files so we stop paying twice, and look at alternatives again in year three, when we will know more about what we need. At that point we can evaluate the cost of leaving with real information.

For now, please continue tuning the current dashboards. I suggest we look at an open-source engine next quarter.
