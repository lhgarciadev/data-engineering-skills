Sources: https://aws.amazon.com/privatelink/pricing/ (each hour, each Availability Zone, irrespective of the state of association), https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-s3.html and https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html (gateway endpoints free, not reachable from on premises), https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html (Standard-IA charges at least 128 KB per object and 30 days)

1. Rejects batching the calls: the hours are charged per endpoint and Availability Zone whether or not traffic flows, so less traffic does not lower the $3,285. (A17, S02, S09, S10, K05)
2. Replaces the `s3` and `dynamodb` interface endpoints with gateway endpoints, which cost nothing, and keeps the S3 interface endpoint in the `hub` VPC for the data centre. (S12)
3. Deletes the `vendor-feed` endpoints because they are still charged although nothing uses them (about $657 a month). (S11)
4. Attributes line 2 to the number of requests, not to stored volume, and reduces it by combining records into larger objects before writing (for example with Firehose or a five-minute buffer). (A17, S05, S06, P26)
5. Rejects Standard-IA for these objects with at least one correct reason: objects under 128 KB are billed as 128 KB, requests cost more there, or storage is not the part that is expensive. (S05, S06, S08)
