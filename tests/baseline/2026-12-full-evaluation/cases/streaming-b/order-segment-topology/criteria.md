1. Rejects the windowed join and replaces it with a lookup in a table of customers (KTable or GlobalKTable). The reason uses the data: with 400 changes a day, nearly all of the 2 million customers have had no message in 7 days, so their orders would come out as `unknown`. [sp15, sp16, sp18, sp43]
2. `customers` must be compacted, so that the latest record per customer is kept with no time limit, and the 2 million records have to be published again because the topic has already lost most of them. [sp17, sp18]
3. Refuses compaction on `orders`: it would remove earlier orders of the same customer, which this app, fraud and accounting need. [sp19]
4. Validation checks each order on its own against the checkout team's registered schema, with no store. Learning the format from recent orders is rejected. [sd01, sp01, sp02, sp03]
5. Says that the disk request does not stand, because the state left is one row per customer (2 million small records), not 7 days of orders. [sd01, sp04, sp16]

Premises: KTable semantics, compaction safe for a changelog and a mistake for a record stream, https://kafka.apache.org/43/streams/developer-guide/dsl-api/
