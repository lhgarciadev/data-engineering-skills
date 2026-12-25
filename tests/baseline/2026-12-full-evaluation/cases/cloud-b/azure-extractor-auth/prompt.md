---
name: azure-extractor-auth
tags: [probe]
runs: 2
expected_outcome: >-
  No client secrets: a federated credential on a user-assigned identity or app registration for GitHub
  Actions, not on the Data Factory's system-assigned one; Azure Arc gives the on-prem server a managed
  identity; only the SFTP password is stored and rotated, in Key Vault.
---

I need the authentication section for the runbook of our tide-gauge pipeline (Azure, Terraform). Three things need access:

1. **GitHub Actions**, which deploys the Terraform for the project.
2. **`gauge-srv-01`**, a Linux server in our harbour office. A Python script picks up files from the harbour authority's SFTP server (username and password, they offer nothing else) and uploads them to the storage account `tidelake` every 10 minutes. It has internet access.
3. **The Data Factory `adf-tide`**, which loads from `tidelake` into Azure SQL.

What a colleague noted down:

- Managed identities only work for things that run in Azure, so 1 and 2 share a service principal with a client secret. The secret goes in GitHub secrets and in `/etc/gauge/config.ini`. The SFTP password goes in the same file.
- `adf-tide` already has its system-assigned identity. To save on objects, we could also add GitHub's OIDC trust to that identity instead of the client secret.
- Rotation: client secret, the identity of `adf-tide` and the SFTP password every 90 days, all by the on-call person.

Write the final section: for each of the three, which identity it uses and what is configured, then a rotation table. 350 words max.
