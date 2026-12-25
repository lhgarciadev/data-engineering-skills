Good morning. I vote yes, and I would like to explain why.

Today every team has its own idea of what an order is, and we lose time explaining differences between reports. One table gives us one truth. PostgreSQL can carry it: 300 orders per second is modest, and with a good index on the order id the page will read its lines quickly.

What I propose for each user:

- **Checkout** writes directly to `orders_wide`, with customer and product data on each line. When a customer changes the address, we update the lines of the order. A trigger can take care of it.
- **The order page** reads from the same table, so customers always see the latest state. We add read replicas if it gets slow.
- **Analysts** query the replicas. With partitions by quarter and some indexes on region and category, 1.1 billion lines are manageable, and they see today's orders without waiting for a nightly load.
- **Catalog** adds its attributes to the shared model too, as a JSON column, so that product data also has a single home.

For the central modelling group, I support the approval of all schema changes. Six weeks is long, so I suggest that we add two people and publish a calendar. Teams can then plan ahead, and the quality of the model stays high because the same people look at each change.

I know that some teams would like to go their own way. But each copy of the data is one more thing that can be wrong, and separate models are how we got here. Let's have one model and make it a good one. Thank you.
