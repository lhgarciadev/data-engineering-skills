Sources: https://docs.aws.amazon.com/apprunner/latest/dg/apprunner-availability-change.html (closed to new customers, ECS Express Mode recommended, no extra charge, pay for Fargate, load balancer and so on), https://aws.amazon.com/lambda/pricing/ (requests plus GB-seconds), https://docs.aws.amazon.com/AmazonECS/latest/developerguide/express-service-work.html (minimum task count 1 by default)

1. Splits the first two by traffic: `partner-lookup` on something that costs nothing while idle (Lambda), because of 300 requests a day and a 10-second timeout; `price-quote` on always-on containers (ECS on Fargate, or similar), because of the constant load and the 120 ms target. One runtime for both fails. (A19, S27, P53, P56, P64)
2. Does not build `explore` as an API over Aurora: free-form analysis goes to a query engine or warehouse with a copy of the data. (P63)
3. Rejects EKS and the four-week evaluation, with the three-person team, the missing cluster, or the fact that stateless hosting is quick to redeploy elsewhere as the reason. (P57, P66)
4. Says App Runner is closed to new customers, names ECS Express Mode or plain ECS on Fargate instead, and says that the running tasks or the load balancer cost money there even without traffic. (P58, P59)
5. Takes the database off its public endpoint and gives the partner the API as the only way in. (P65)
