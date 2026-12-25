## Authentication

**1. GitHub Actions**

Uses the service principal `sp-tide` with a client secret. The secret is stored in the repository as `AZURE_CLIENT_SECRET`, and `azure/login` reads it. Role: Contributor on the resource group.

As a later improvement, the OIDC trust with GitHub can be added to `adf-tide`'s system-assigned identity. That removes the secret from GitHub without creating another object. In the Azure portal: Data Factory > Identity > Federated credentials.

**2. `gauge-srv-01`**

This server is outside Azure, so managed identities are not available. It uses the same service principal `sp-tide`.

- `/etc/gauge/config.ini` holds `client_id`, `client_secret` and `sftp_password`.
- File permissions `600`, owner `gauge`.
- Role: Storage Blob Data Contributor on `tidelake`.

**3. `adf-tide`**

Uses its system-assigned identity, with Storage Blob Data Reader on `tidelake` and a contained user in Azure SQL.

## Rotation

| Credential | Where | Every | Who |
|---|---|---|---|
| Client secret of `sp-tide` | GitHub, `config.ini` | 90 days | On-call |
| Identity of `adf-tide` | Data Factory (switch off and on to renew it) | 90 days | On-call |
| SFTP password | `config.ini` | 90 days, coordinated with the harbour authority | On-call |

Notes:

- Put a reminder in the calendar 10 days before each date.
- After switching the identity of `adf-tide` off and on, assign its roles again, since the object ID changes.
- Create two client secrets that overlap, so that rotation doesn't interrupt the 10-minute uploads.
- Monitor sign-in failures of `sp-tide` in the Entra ID logs.
