**Go, on all three items.**

1. **Great Expectations: approve.** Two incidents in one quarter show that we need a proper quality framework. Three weeks is a reasonable investment, the data docs give stakeholders visibility, and starting with one table is the best way to learn the tool. Adopting something small now would only mean a migration later.

2. **Dataclass at the endpoint: approve.** Declaring `amount: float` gives us a typed contract with the partner and keeps the endpoint fast, without another dependency there. The endpoint should accept everything it can, so that we never lose an event; the later checks will catch whatever slips through.

3. **Pydantic per row before the write: approve.** One `Booking` model for each row is easy to read, and a validator can compare `checkin` with `checkout`. For 8 million rows I would run it in batches of 100,000 and in parallel to keep the time down. For the unique ids, add a set that collects the ids already seen in the loop.

**Order of work**
- Week 1: dataclass and Pydantic model.
- Weeks 2 to 4: Great Expectations project, suites, data docs and the checkpoint.

With this, both incidents would have been caught before the write. I suggest that we present the data docs to the partner as well, since they are a good basis for the discussion about quality.
