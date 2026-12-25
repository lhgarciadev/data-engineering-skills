| Concept | AWS | Azure | Google Cloud |
|---|---|---|---|
| Identity that a VM or job has without storing a key | IAM service user | Workload identity (Azure AD) | Service account |
| What puts that identity on a VM | Access key in the instance's metadata (IMDSv2) | Managed Service Identity (MSI) | Attached at creation |
| Encryption key that we control | CMK (customer master key) | CMK / BYOK | CSEK (customer-supplied encryption key) |
| Key used if we configure nothing (object storage) | AWS managed key `aws/s3` | Microsoft tier customer key | Default CMEK |
| Private connection to a managed service | VPC gateway endpoint | VNet service endpoint | VPC Network Peering |
| Trust for a workload outside the provider, without keys | IAM Roles Anywhere, or an OIDC identity provider | Workload identity federation | GKE Workload Identity |

**Corrections**

- AWS identity: "IAM user for services" becomes "IAM service user", which is shorter.
- AWS VM row: added IMDSv2, the current version of the metadata service.
- Azure VM row: removed "extension", since MSI no longer needs one.
- Azure key: added CMK, so that it is the same term as in AWS and people can search for one abbreviation in both clouds.
- Google Cloud key: added the abbreviation CSEK.
- Private connection: added "VPC" and "VNet" to the names, to make clear which network they belong to.

The other cells were already right. I recommend using "CMK" as the common term in your internal documents for all three clouds, and "workload identity" for the identity row, since everybody understands both.
