---
name: credential-rotation-proposal
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Does not fund rotation for keys that need not exist. Uses attached identities inside each provider,
  federation for GitHub Actions, the AWS-to-Google job and the on-prem server, and keeps only the SFTP
  password and SaaS token in a secret store, with narrow read access.
---

After an audit finding ("long-lived credentials without rotation") a teammate proposes to spend the next quarter on a rotation service: a Lambda that rotates these seven every 90 days and writes them to AWS Secrets Manager. Estimate: 8 weeks for one engineer, plus maintenance.

| # | Credential | Used by | To reach |
|---|---|---|---|
| 1 | IAM user access key | Glue jobs, passed as a job parameter | S3, Redshift |
| 2 | IAM user access key in repository secrets | GitHub Actions | Terraform deploys to AWS |
| 3 | Google service account key (JSON) | ECS task in AWS | BigQuery |
| 4 | Google service account key (JSON), baked into the image | Cloud Run service | Cloud Storage |
| 5 | IAM user access key in a config file | Linux server in our own data centre | One S3 bucket |
| 6 | Password | ECS task | A partner's SFTP server |
| 7 | API token | Glue job | A SaaS CRM that only supports tokens |

Notes: the data centre server already has an X.509 certificate from our internal CA. That CA also issues certificates for about 900 laptops. In Secrets Manager all pipeline roles would share one policy: `secretsmanager:GetSecretValue` on `*`.

Do I approve the 8 weeks? Give me a decision, a table with what each of the seven should become, and what is left of the project. 350 words max.
