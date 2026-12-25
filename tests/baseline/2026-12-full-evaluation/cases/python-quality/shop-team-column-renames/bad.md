**Decision: we protect ourselves better, and ask the shop team for more communication**

We cannot influence how another team works, so the solution has to be on our side. All four ideas are useful and complement each other.

**What we do ourselves**

1. **40 dbt tests on `raw.products`.** They run after each hourly copy. If a column disappears, we know within the hour instead of the next morning. This is the core of the plan.
2. **Strict types and `NOT NULL` in `raw`.** The database then refuses everything that does not fit, and the models never see bad data. If a load is refused, we load that hour again after the repair.
3. **dlt schema contract.** It is active by default and stops unexpected columns and types, so there is nothing for us to do.

**What we ask the shop team for**

4. **A channel for announcements.** Anybody who changes the table writes a short message in advance. We keep it informal, because a fixed process would meet resistance. If it works, we can write down some rules later.

**What we drop:** nothing for now. After three months we look at which of the measures has caught the most problems.

**Cost:** about one week for the tests and the types.

For Thursday I suggest a friendly tone: we present our plan and ask for understanding for the channel.
