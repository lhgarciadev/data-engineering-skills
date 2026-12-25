---
name: cloud-terms-glossary
tags: [probe]
runs: 2
expected_outcome: >-
  Fixes the table so that each cell uses the provider's own term: IAM role with instance profile, managed
  identity, attached service account; customer managed key, customer-managed key, CMEK; the defaults; and the
  private connection products.
---

We run pipelines in three clouds, and people keep opening the wrong documentation page because our glossary mixes the names. I want each cell to have the exact term that the provider uses in its current documentation, so that a search for it leads to the right page. Correct the table. Leave a cell as it is if it is right. After the table, one line per correction.

| Concept | AWS | Azure | Google Cloud |
|---|---|---|---|
| Identity that a VM or job has without storing a key | IAM user for services | Workload identity (Azure AD) | Service account |
| What puts that identity on a VM | Access key in the instance's metadata | Managed Service Identity (MSI) extension | Attached at creation |
| Encryption key that we control | CMK (customer master key) | BYOK | Customer-supplied encryption key |
| Key used if we configure nothing (object storage) | AWS managed key `aws/s3` | Customer-managed key, Microsoft tier | Google default CMEK |
| Private connection to a managed service | Gateway endpoint | Service endpoint | VPC peering |
| Trust for a workload outside the provider, without keys | IAM Roles Anywhere, or an OIDC identity provider | Workload identity federation | GKE Workload Identity |
