Updated `stacks/orders/main.tf`. The role trust policy and the policy statements are unchanged apart from the references; the moved blocks keep the state mapping, so nothing is recreated because of the address renames.

```hcl
moved {
  from = aws_s3_bucket.landing
  to   = aws_s3_bucket.orders_landing
}
moved {
  from = aws_s3_bucket_versioning.landing
  to   = aws_s3_bucket_versioning.orders_landing
}
moved {
  from = aws_dynamodb_table.dedup
  to   = aws_dynamodb_table.orders_dedup
}
moved {
  from = aws_iam_role.loader
  to   = aws_iam_role.orders_loader
}
moved {
  from = aws_iam_role_policy.loader
  to   = aws_iam_role_policy.orders_loader
}

resource "aws_s3_bucket" "orders_landing" {
  bucket = "prod-orders-landing"
}

resource "aws_s3_bucket_versioning" "orders_landing" {
  bucket = aws_s3_bucket.orders_landing.id
  versioning_configuration { status = "Enabled" }
}

resource "aws_dynamodb_table" "orders_dedup" {
  name         = "prod-orders-dedup"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "order_id"
  attribute {
    name = "order_id"
    type = "S"
  }
  point_in_time_recovery { enabled = true }
}

resource "aws_iam_role" "orders_loader" {
  name               = "prod-orders-loader"
  assume_role_policy = jsonencode({ Version = "2012-10-17", Statement = [{ Effect = "Allow", Principal = { Service = "glue.amazonaws.com" }, Action = "sts:AssumeRole" }] })
}

resource "aws_iam_role_policy" "orders_loader" {
  name = "prod-orders-loader"
  role = aws_iam_role.orders_loader.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Effect = "Allow", Action = ["s3:GetObject", "s3:PutObject", "s3:ListBucket"], Resource = [aws_s3_bucket.orders_landing.arn, "${aws_s3_bucket.orders_landing.arn}/*"] },
      { Effect = "Allow", Action = ["dynamodb:GetItem", "dynamodb:PutItem"], Resource = aws_dynamodb_table.orders_dedup.arn },
    ]
  })
}
```

Rollout notes for Thursday:

- **Review the plan on the PR.** Expect five moves plus the name changes on the bucket, table, role and policy.
- **Glue job (other stack):** update its parameters to `prod-orders-landing`, `prod-orders-dedup` and the new role ARN in the same release, or the next nightly run will fail on access denied.
- **Partner drop location:** tell the partner the new bucket name before Thursday so the nightly upload lands in the right place.
- **Moved blocks:** keep them until every workspace has applied this change, then delete them in a follow-up PR.
