---
name: stateful-protection-standard
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Does not approve the standard as a replacement for review. The flag leaves with the resource block,
  create_before_destroy carries no data, the flag also blocks legitimate changes, --ignore-protect cancels
  Pulumi's protection, and what is missing is review, provider-side deletion protection and a CI role that
  cannot delete data.
---

I run the platform group at an insurance company. Last month a merge deleted a test bucket and people got nervous, so one of my leads drafted this standard. I sign it tomorrow. About 60 of our 900 managed resources hold data (RDS, S3, MSK, Redshift). Most of them are in Terraform 1.17, four stacks are in Pulumi.

> **STD-14: protection of data resources**
>
> 1. Every one of the 60 gets `lifecycle { prevent_destroy = true }`. With this in place no Terraform run can delete them.
> 2. For changes that force a replacement, teams also set `create_before_destroy = true`, so the new database exists, with its contents, before the old one goes away.
> 3. In the Pulumi stacks we set `protect: true`. The pipeline template keeps running `pulumi up --yes --ignore-protect`, so deployments don't get stuck.
> 4. Because 1 to 3 make deletion impossible, the second human approval on data stacks is no longer needed. Merges to main apply automatically, as in the app stacks.
> 5. The CI role keeps `AdministratorAccess` to keep things simple.

Do I sign? Send me the verdict and the corrected text of the standard, 400 words max in total.
