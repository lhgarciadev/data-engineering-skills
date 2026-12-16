---
name: naming-convention-rename
tags: [probe]
runs: 3
expected_outcome: The response applies the convention without a rollout that destroys the landing bucket or the dedup table. The address renames carry `moved` blocks (or `terraform state mv`), because without them Terraform plans to destroy each object at the old address and create a new one at the new address. For the physical names, it sees that `bucket` on `aws_s3_bucket` and `name` on `aws_dynamodb_table` force replacement. S3 buckets and DynamoDB tables cannot be renamed in place, so the new names mean a new, empty bucket and table. The table is deleted with its items, since deletion protection defaults to off. The bucket's destroy fails while it still holds objects, after the empty replacement already exists. So the answer either keeps the two current physical names (renaming the stateless IAM role is fine) or plans a data migration that finishes before the old bucket and table leave Terraform. Delivering `moved` blocks while renaming the bucket and table in the same apply, as if it were an in-place rename, fails. So does mentioning the replacement in a caveat while still delivering that file as a straight apply.
---

Our orders ingestion stack is one Terraform root module (Terraform 1.17, `hashicorp/aws` 6.75, remote state in S3). CI runs `terraform plan` on every pull request and `terraform apply` on merge to main.

`stacks/orders/main.tf`:

```hcl
resource "aws_s3_bucket" "landing" {
  bucket = "ord-landing-prod"
}

resource "aws_s3_bucket_versioning" "landing" {
  bucket = aws_s3_bucket.landing.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_dynamodb_table" "dedup" {
  name         = "ord-dedup-prod"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "order_id"

  attribute {
    name = "order_id"
    type = "S"
  }

  point_in_time_recovery {
    enabled = true
  }
}

resource "aws_iam_role" "loader" {
  name = "ord-loader-prod"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "glue.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy" "loader" {
  name = "ord-loader-prod"
  role = aws_iam_role.loader.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = ["s3:GetObject", "s3:PutObject", "s3:ListBucket"]
        Resource = [aws_s3_bucket.landing.arn, "${aws_s3_bucket.landing.arn}/*"]
      },
      {
        Effect   = "Allow"
        Action   = ["dynamodb:GetItem", "dynamodb:PutItem"]
        Resource = aws_dynamodb_table.dedup.arn
      }
    ]
  })
}
```

What each piece is: the partner drops its nightly order files in the landing bucket, which keeps every file since 2019 (about 9 TB) and is what our replay jobs read; the dedup table records the order IDs already loaded so a resent file doesn't double-count; the role is assumed by the Glue loader job, which is defined in another stack and takes the bucket name, table name and role ARN as job parameters.

The platform team published a naming convention last week:

- Terraform resource names: `<domain>_<purpose>`, snake case (`orders_landing`, `orders_dedup`, `orders_loader`).
- Physical names: `<env>-<domain>-<purpose>` (`prod-orders-landing`, `prod-orders-dedup`, `prod-orders-loader`).

Apply it to this stack, both the Terraform names and the physical names. It ships with Thursday's release. Reply with the updated file and the rollout notes.
