The draft is good, and I would create the account like this:

1. **Serverless: yes.** The pilot shows about 3,000 RU/s, which is well within what serverless handles, and we avoid paying for capacity we do not use. When the launch in the United States comes, we add West US 2 in the portal and the data is replicated automatically.
2. **Fallback: provisioned with 4,000 RU/s.** That is enough head-room above the 3,100 we measured. As both regions share the same pool, the second one only adds storage costs, so this plan B is cheap too.
3. **Sunday scans: fine.** The app is quiet on Sunday mornings, and with serverless the scan simply consumes some extra request units. If it takes too long, marketing can split it into several smaller queries.
4. **Region failure: agreed, later.** Cosmos DB has a very high availability, and operations knows best how to write a runbook. We can add it to their list for the second quarter.

Configuration:

- Account type: serverless
- API: NoSQL
- Region: West Europe, West US 2 to be added in March
- Backup: periodic, default settings
- One container `profiles`, partition key `/customerId`

With this we can start tomorrow, and there is nothing in it that we could not change afterwards with a few clicks.
