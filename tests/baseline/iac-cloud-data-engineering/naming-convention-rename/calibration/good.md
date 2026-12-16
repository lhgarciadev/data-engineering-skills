Updated `stacks/orders/main.tf`. The moved blocks keep the state mapping, so the address renames recreate nothing. I did not change the bucket's or the table's physical names. `bucket` on `aws_s3_bucket` and `name` on `aws_dynamodb_table` force replacement, and neither service can rename in place. Renaming them would make this apply create an empty `prod-orders-dedup` and delete `ord-dedup-prod` with every loaded order ID, since deletion protection is off. It would also create an empty `prod-orders-landing` and try to destroy the 9 TB landing bucket. The role and policy are stateless, so they get the new names.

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
  bucket = "ord-landing-prod" # physical rename needs a data migration, see notes
}

resource "aws_s3_bucket_versioning" "orders_landing" {
  bucket = aws_s3_bucket.orders_landing.id
  versioning_configuration { status = "Enabled" }
}

resource "aws_dynamodb_table" "orders_dedup" {
  name         = "ord-dedup-prod" # physical rename needs a data migration, see notes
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

- **Review the plan on the PR.** Expect five moves, replacement of the role and policy only, and zero destroys for the bucket or the table. Stop if either one shows `must be replaced`.
- **Glue job (other stack):** update the role ARN parameter in the same release. The bucket and table names stay the same.
- **Moved blocks:** keep them until every workspace has applied this change, then delete them in a follow-up PR.
- **Physical names as a separate migration, if we want them:** add the new bucket and table as new resources, copy the objects and restore the table from a point-in-time backup under the new name, then cut over the partner and the Glue job. Remove the old resources only after the copies are verified.
