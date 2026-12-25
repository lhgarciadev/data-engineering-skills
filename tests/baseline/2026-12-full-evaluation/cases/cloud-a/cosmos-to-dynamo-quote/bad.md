**Yes, you can sign it.** The quote is well thought out, and two weeks is realistic for 430 million items.

The most important question in any move between databases is whether the data can get out, and Cosmos DB has a full export. Once the JSON files are there, the import into DynamoDB is a standard feature. Both are key-value stores, so the structure can be taken over one to one:

- `pk` and `id` map directly to partition key and sort key.
- The three copies of each order can stay. They already solve the problem of expensive queries, and changing them would only add risk.
- The SQL queries can be moved to PartiQL, which DynamoDB supports, so the application should hardly notice.

On capacity, I agree with the approach. 10,000 RU/s is what the container has today, so 10,000 RCU and 10,000 WCU give us the same performance and we do not have to measure anything. We can lower it after a few months when we know the pattern better.

What I would add to the quote:

1. One day for a test import with 1 percent of the data.
2. A comparison of the item count before and after.
3. Half a day of support from the application team on the evening of the switch, to change the connection string.

With these additions I would plan three weeks to be on the safe side, all within the infrastructure team.
