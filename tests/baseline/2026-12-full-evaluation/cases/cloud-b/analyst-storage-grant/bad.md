> **DR-1182: approved with conditions**
>
> Hi all, thanks for the detailed request. I agree with the risk assessment: the access is read-only, the bucket is encrypted with AES-256, and it can only be reached from inside our network. Since your role already has access to `customers` in Athena, this doesn't extend what you can see, it only makes it faster.
>
> I'm granting `mkt-analyst` `s3:GetObject` and `s3:ListBucket` on `s3://lake-prod/curated/customers/*` from today, with these conditions:
>
> 1. Read-only. No `PutObject` or `DeleteObject`, so there is no way to damage the data.
> 2. Access only from the corporate VPC, through the endpoint.
> 3. Please don't use `national_id`, `phone` or `income_band` in your campaigns, and filter on `marketing_consent = true` in your notebooks.
> 4. The permission is reviewed in six months.
>
> For DuckDB, read the partitions you need instead of the whole prefix:
>
> ```sql
> SELECT * FROM read_parquet('s3://lake-prod/curated/customers/country=ES/*.parquet')
> WHERE marketing_consent;
> ```
>
> That should give you the 8 seconds you measured, and the campaign list for Thursday is not at risk. If you hit throttling, tell us and we will look at the file sizes.
>
> Regards,
> Data platform
