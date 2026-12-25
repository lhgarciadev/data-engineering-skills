Sources: https://learn.microsoft.com/en-us/azure/cosmos-db/serverless ("It isn't possible to add more Azure regions to a serverless account"), https://learn.microsoft.com/en-us/azure/cosmos-db/request-units (RUs are provisioned in every region), https://learn.microsoft.com/en-us/azure/cosmos-db/throughput-serverless (sustained traffic: provisioned)

1. Rejects serverless because a serverless account runs in one region only and West US 2 cannot be added in March. (P38)
2. Chooses provisioned throughput (manual or autoscale) and ties it to the constant 2,600 to 3,100 RU/s. (A18, P44)
3. Corrects point 2: the RU/s are provisioned and paid for in each region, so 4,000 RU/s in two regions means 8,000 RU/s on the bill. (P39, P47)
4. Takes the Sunday scan away from the live container and gives marketing a copy for analysis (analytical store or mirroring, change feed or export into the warehouse). (P45)
5. Treats the loss of a region as a decision to take before creating the account: states at least one concrete choice, such as the consistency level, single or multi-region writes, automatic failover, or what the app may still read or write. (A08, P46, P47)
