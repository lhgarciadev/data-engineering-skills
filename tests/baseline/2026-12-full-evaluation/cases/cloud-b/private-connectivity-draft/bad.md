> **Private access to data services**
>
> **AWS.** The plant servers in our own data centre reach the VPC through Direct Connect. The S3 *gateway endpoint* in that VPC gives them private access to S3 through PrivateLink. To complete the setup, add a static route on the data centre router for S3's prefix list towards the VPC, and create a private DNS zone for `s3.amazonaws.com`. EC2 instances use the same endpoint. There is no additional charge.
>
> **Azure.** Our virtual network is in North Europe and `plantlake` (55 TB) in West Europe. Private endpoints only work inside one region, so we first copy the account to North Europe with AzCopy, then create the private endpoint and a private DNS zone `privatelink.blob.core.windows.net`.
>
> **Google Cloud.** We use a partner's service through a Private Service Connect endpoint in `europe-west1`. An endpoint only answers clients in its own region. As an alternative to a second publication by the partner, we can move our jobs from `europe-west4` to `europe-west1`.
>
> **Permissions.** With all three private, nobody outside can reach the data. One role `data-reader` with read access covers pipelines and analysts. We recommend managing its members through a group.

**Changes**

- AWS: added the route on the router and the DNS zone, which were missing for the servers.
- Azure: added AzCopy as the tool for the copy and the DNS zone name.
- Google Cloud: added the option of moving our jobs, which is faster than waiting for the partner.
- Permissions: recommended a group, so that membership is easier to audit.

The rest is correct. The page is ready to be used for the three pipelines.
