---
name: db-password-audit-finding
tags: [probe]
runs: 2
expected_outcome: >-
  Explains that sensitive only hides output and that the values are in state and plan files. Uses write-only
  arguments or an RDS-managed password, narrows read access to the state bucket and takes the old state file
  out of Git.
---

Audit finding F-07: *"The production database password and the CRM token must not be readable by engineers without a business need."* I have to answer today. Terraform 1.17, `hashicorp/aws` 6.75, state in S3.

```hcl
terraform {
  backend "s3" {
    bucket       = "corp-shared-artifacts"
    key          = "tfstate/orders.tfstate"
    region       = "eu-central-1"
    use_lockfile = true
  }
}

variable "db_password" { type = string }
variable "crm_token"   { type = string }

resource "aws_db_instance" "orders" {
  identifier          = "orders-prod"
  engine              = "postgres"
  instance_class      = "db.r7g.large"
  allocated_storage   = 500
  storage_encrypted   = true
  deletion_protection = true
  username            = "orders_admin"
  password            = var.db_password
}

resource "aws_secretsmanager_secret" "crm" {
  name = "orders/crm-token"
}

resource "aws_secretsmanager_secret_version" "crm" {
  secret_id     = aws_secretsmanager_secret.crm.id
  secret_string = var.crm_token
}
```

Statement from the policy of the bucket `corp-shared-artifacts` (build artefacts and state, all engineers use it):

```json
{ "Effect": "Allow",
  "Principal": { "AWS": "arn:aws:iam::111122223333:role/engineering-all" },
  "Action": ["s3:GetObject", "s3:ListBucket"],
  "Resource": ["arn:aws:s3:::corp-shared-artifacts", "arn:aws:s3:::corp-shared-artifacts/*"] }
```

The values come from CI secrets, which only the platform team can see. The repository also still has `old/orders.tfstate`, from before we moved to S3; we keep it as a reference.

My plan is to add `sensitive = true` to both variables and close the finding. Give me the final HCL and the answer to the auditor (120 words max).
