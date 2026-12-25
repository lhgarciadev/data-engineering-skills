---
name: private-connectivity-draft
tags: [probe]
runs: 2
expected_outcome: >-
  Corrects four statements: an S3 gateway endpoint does not serve on-premises hosts and is not PrivateLink; an
  Azure private endpoint can target an account in another region; Private Service Connect endpoints can be
  opened to other regions; and private access does not justify a broad read role.
---

Our network team asked me to review this page before three pipelines get built from it. Correct what is technically wrong and leave the rest as it is. Reply with the corrected page and one line per change explaining why.

> **Private access to data services**
>
> **AWS.** The plant servers in our own data centre reach the VPC through Direct Connect. We created an S3 *gateway endpoint* in that VPC, so the servers already reach S3 privately through PrivateLink. They only need a route to the VPC. EC2 instances in the VPC use the same endpoint. There is no additional charge.
>
> **Azure.** Our virtual network is in North Europe and the storage account `plantlake` (55 TB) is in West Europe. Private endpoints only work inside one region, so we first copy `plantlake` to a new account in North Europe, then create the private endpoint in our network.
>
> **Google Cloud.** We consume a partner's service through a Private Service Connect endpoint in `europe-west1`. Our jobs in `europe-west4` can't reach it, because an endpoint only answers clients in its own region and that can't be changed. We therefore ask the partner to publish the service a second time in `europe-west4`.
>
> **Permissions.** Once all three are private, nobody outside can reach the data. That lets us simplify: one role `data-reader` with read access to all buckets and accounts, given to all pipelines and analysts.
